// Mario Party 1's board backgrounds, made by the program itself. On a PC the helper program makes them on the first start
// (mpu_mp1_backgrounds, ultimate_handoff.cpp), and an Xbox app can't start another program: here the game's own decoder
// (mp1_hvq.c, which tools/gen_mp1_hvq.py takes out of Mario Party 1's recompiled code) runs on a memory of its own, with
// nothing of the game around it, and writes the same file, byte for byte (engines/mp1 src/game/ultimate_helper.cpp says
// what is in it).
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <memory>
#include <string>
#include <thread>
#include <utility>
#include <vector>

#include "recomp.h"

extern "C" {
    void mp1hvq_tables(uint8_t* rdram, recomp_context* ctx); // func_8007FAC0: the decoder's tables
    void mp1hvq_tile(uint8_t* rdram, recomp_context* ctx);   // func_8007F54C(tile, pixels, width, work): 64x48 pixels
}

namespace {
    namespace fs = std::filesystem;

    constexpr size_t RomSize = 0x2000000;
    constexpr uint32_t Store = 0xFE2310;                     // in the ROM: u32 how many, u32 offsets
    constexpr int Backgrounds = 105;
    constexpr int Boards[8] = { 0, 7, 18, 27, 39, 47, 56, 68 }; // the eight boards' come first
    constexpr uint32_t TileMax = 0x4000, TilePixels = 64 * 48;
    // The memory: the game's program at its place (its first megabyte, 0x1000 in the ROM), then ours, past all it uses.
    constexpr size_t MemorySize = 0x800000;
    constexpr uint32_t Program = 0x400, ProgramSize = 0x100000;
    constexpr uint32_t Tile = 0x400000, Pixels = 0x410000, Work = 0x420000, Stack = 0x500000;

    uint32_t be32(const uint8_t* p) { return uint32_t(p[0]) << 24 | uint32_t(p[1]) << 16 | uint32_t(p[2]) << 8 | p[3]; }
    void put32(std::vector<uint8_t>& out, uint32_t v) { for (int i = 0; i < 4; i++) out.push_back(uint8_t(v >> (8 * i))); }

    bool read_rom(const fs::path& path, std::vector<uint8_t>& rom) {
        std::ifstream f(path, std::ios::binary);
        rom.resize(RomSize);
        if (!f.read(reinterpret_cast<char*>(rom.data()), std::streamsize(RomSize))) return false;
        if (rom[0] == 0x37) for (size_t i = 0; i < RomSize; i += 2) std::swap(rom[i], rom[i + 1]); // .v64
        else if (rom[0] == 0x40) for (size_t i = 0; i < RomSize; i += 4) { std::swap(rom[i], rom[i + 3]); std::swap(rom[i + 1], rom[i + 2]); } // .n64
        return rom[0] == 0x80 && rom[1] == 0x37;
    }

    struct Decoder {
        std::unique_ptr<uint8_t[]> memory = std::make_unique<uint8_t[]>(MemorySize); // (zeros)
        recomp_context ctx{};

        explicit Decoder(const std::vector<uint8_t>& rom) {
            put(Program, rom.data() + 0x1000, ProgramSize);
            call(mp1hvq_tables, 0, 0, 0, 0);
        }
        void put(uint32_t at, const uint8_t* from, size_t size) { // (the memory keeps its words in this machine's order)
            for (size_t i = 0; i < size; i++) memory[(at + i) ^ 3] = from[i];
        }
        void call(recomp_func_t* f, uint32_t a, uint32_t b, uint32_t c, uint32_t d) {
            ctx = {};
            ctx.f_odd = &ctx.f0.u32h;
            ctx.r4 = address(a); ctx.r5 = address(b); ctx.r6 = c; ctx.r7 = address(d);
            ctx.r29 = address(Stack);
            f(memory.get(), &ctx);
        }
        static gpr address(uint32_t at) { return gpr(int64_t(int32_t(0x80000000u + at))); }
        void tile(const uint8_t* from, uint32_t size, std::vector<uint8_t>& out) {
            put(Tile, from, (size + 15) & ~15u);
            call(mp1hvq_tile, Tile, Pixels, 0x40, Work);
            for (uint32_t i = 0; i < TilePixels * 2; i++) out.push_back(memory[(Pixels + i) ^ 3]);
        }
    };
}

bool mpu_make_mp1_backgrounds(const fs::path& rom_path, const fs::path& out) {
    const auto start = std::chrono::steady_clock::now();
    std::vector<uint8_t> rom;
    if (!read_rom(rom_path, rom)) return false;

    // Which, in the file's order: the boards', then every other one by its number.
    std::vector<int> which(std::begin(Boards), std::end(Boards));
    for (int bg = 0; bg < Backgrounds; bg++) {
        bool board = false;
        for (int b : Boards) board = board || b == bg;
        if (!board) which.push_back(bg);
    }

    // Each on its own (a few threads, a decoder each), then all in their order.
    std::vector<std::vector<uint8_t>> made(which.size());
    std::atomic<size_t> next{ 0 };
    const auto work = [&]() {
        Decoder decoder(rom);
        for (size_t k; (k = next++) < which.size(); ) {
            const size_t base = Store + be32(rom.data() + Store + 4 + 4 * size_t(which[k]));
            if (base + 8 > RomSize) continue;
            const uint8_t* const at = rom.data() + base;
            const uint32_t n = be32(at);
            if (n < 3 || n > 500) continue;
            std::vector<uint8_t>& to = made[k];
            to.reserve(0x48 + size_t(n - 2) * TilePixels * 2);
            put32(to, uint32_t(which[k]));
            put32(to, n - 2);
            const uint8_t* const header = at + be32(at + 4);
            to.insert(to.end(), header, header + 0x40);
            for (uint32_t t = 1; t <= n - 2; t++) {
                const uint32_t from = be32(at + 4 + 4 * t), end = be32(at + 8 + 4 * t);
                decoder.tile(at + from, std::min(end - from, TileMax), to);
            }
        }
    };
    std::vector<std::thread> threads;
    for (unsigned k = 1; k < std::clamp(std::thread::hardware_concurrency(), 1u, 6u); k++) threads.emplace_back(work);
    work();
    for (std::thread& t : threads) t.join();

    std::vector<uint8_t> all = { 'M', 'P', 'U', '1', 'B', 'G', '0', '2' };
    uint32_t count = 0;
    for (const std::vector<uint8_t>& one : made) count += !one.empty();
    put32(all, count);
    for (const std::vector<uint8_t>& one : made) all.insert(all.end(), one.begin(), one.end());

    // Whole or not at all: under another name first.
    std::error_code ec;
    fs::path tmp = out;
    tmp += ".tmp";
    {
        std::ofstream f(tmp, std::ios::binary | std::ios::trunc);
        if (!f.write(reinterpret_cast<const char*>(all.data()), std::streamsize(all.size()))) return false;
    }
    fs::rename(tmp, out, ec);
    fprintf(stderr, "[ultimate] MP1's board backgrounds: %u made, %zu bytes, %lld ms%s%s\n", count, all.size(),
            (long long)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count(),
            ec ? ", not kept: " : "", ec ? ec.message().c_str() : "");
    return !ec;
}
