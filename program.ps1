function Get-WindowsKey {
  $keyPath = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion"
  $digitalProductId = (Get-ItemProperty -Path $keyPath).DigitalProductId
  $chars = "BCDFGHJKMPQRTVWXY2346789"
  $key = ""
  for ($i = 66; $i -ge 52; $i--) {
    $accumulator = 0
    for ($j = 14; $j -ge 0; $j--) {
      $accumulator = $accumulator * 256 -bxor $digitalProductId[$j + 52]
      $digitalProductId[$j + 52] = [math]::Floor($accumulator / 24)
      $accumulator = $accumulator % 24
    }
    $key = $chars[$accumulator] + $key
  }
  return $key -replace "(.{5})(?!$)",'$1-'
}
Get-WindowsKey
