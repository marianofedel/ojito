#!/usr/bin/env python3
"""Arma "Abrir Ojito.bat": un solo archivo para Windows que levanta Ojito en
http://localhost (sin instalar nada) y abre el navegador. Lleva ojito.html
adentro, así que alcanza con bajar este archivo y hacerle doble clic.

Uso: python3 build_local.py   (después de python3 build.py)
"""
from pathlib import Path

HERE = Path(__file__).parent
html = (HERE / 'ojito.html').read_text(encoding='utf-8')
assert 'PS-INICIO' not in html and 'PS-FIN' not in html

# Parte que ejecuta cmd.exe. Las marcas se buscan armadas por partes
# (':'+':PS-INICIO') para que IndexOf no encuentre esta misma línea.
BAT = r'''@echo off
setlocal
title Ojito en tu compu
set "OJITO_FILE=%~f0"
powershell -NoProfile -Command "$t=[IO.File]::ReadAllText($env:OJITO_FILE,[Text.Encoding]::UTF8);$m1=':'+':PS-INICIO';$m2=':'+':PS-FIN';$a=$t.IndexOf($m1)+$m1.Length;$b=$t.IndexOf($m2);iex $t.Substring($a,$b-$a)"
echo.
pause
exit /b
'''

# Parte que ejecuta PowerShell (viene con Windows). Sirve solo en localhost.
PS = r'''
$ErrorActionPreference = 'Stop'
$t = [IO.File]::ReadAllText($env:OJITO_FILE, [Text.Encoding]::UTF8)
$fin = ':' + ':PS-FIN'
$i = $t.IndexOf($fin) + $fin.Length
$i = $t.IndexOf("`n", $i) + 1
$bytes = [Text.Encoding]::UTF8.GetBytes($t.Substring($i))

$listener = $null
foreach ($p in 8137..8146) {
  $l = New-Object System.Net.HttpListener
  $l.Prefixes.Add("http://localhost:$p/")
  try { $l.Start(); $listener = $l; $port = $p; break } catch { $l.Close() }
}
if (-not $listener) {
  Write-Host 'No pude abrir Ojito: los puertos 8137 a 8146 estan ocupados.'
  return
}

$url = "http://localhost:$port/"
Write-Host ''
Write-Host "  Ojito esta andando en $url"
Write-Host '  Se abre solo en tu navegador. Si no, copia esa direccion.'
Write-Host '  Para apagarlo, cerra esta ventana.'
Write-Host ''
Start-Process $url

while ($listener.IsListening) {
  $ctx = $listener.GetContext()
  $res = $ctx.Response
  try {
    $path = $ctx.Request.Url.AbsolutePath
    if ($path -eq '/' -or $path -eq '/index.html') {
      $res.ContentType = 'text/html; charset=utf-8'
      $res.AddHeader('Cache-Control', 'no-store')
      $res.ContentLength64 = $bytes.Length
      $res.OutputStream.Write($bytes, 0, $bytes.Length)
    } else {
      $res.StatusCode = 404
    }
  } catch {} finally { $res.Close() }
}
'''

out = (BAT + '::PS-INICIO\n' + PS + '\n::PS-FIN\n').replace('\r\n', '\n').replace('\n', '\r\n') + html
(HERE / 'Abrir Ojito.bat').write_bytes(out.encode('utf-8'))
print('Abrir Ojito.bat', len(out.encode('utf-8')) // 1024, 'KB')
