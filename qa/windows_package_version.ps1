# Resolve package names from the canonical desktop version, without importing app code.
function Get-MeetingSplitPackageVersion([string]$VersionFile) {
    $source = Get-Content -LiteralPath $VersionFile -Raw -ErrorAction Stop
    $matches = [regex]::Matches($source, '(?m)^VERSION[ \t]*=[ \t]*"([0-9]+\.[0-9]+\.[0-9]+)"[ \t]*\r?$')
    if ($matches.Count -ne 1) { throw 'Expected exactly one canonical numeric MeetingSplit version.' }
    return $matches[0].Groups[1].Value
}
