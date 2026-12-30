# Busca tus tres ROM en una carpeta (y en las que tenga dentro, también en los .zip) y las deja en para-la-consola\, con el nombre que
# espera el juego. Las reconoce por su contenido: da igual cómo se llamen, y si son .z64, .n64 o .v64. Las tuyas no se tocan.
#   roms.ps1 -Carpeta D:\ROMS
param([Parameter(Mandatory)][string]$Carpeta)
. (Join-Path $PSScriptRoot 'comun.ps1')
Confirm-Ruta $Carpeta 'Escribe la carpeta donde están tus ROM.'
$python = Find-Python
& $python -X utf8 (Join-Path $PSScriptRoot 'roms.py') $Carpeta $roms
if ($LASTEXITCODE) { throw 'Faltan ROM: sin las tres, el juego no se puede compilar.' }
