param(
    [string]$Source = "D:\AI_Agents\Documents\Agent-Resources\Skills\My-Custom-Skills\Skills\Documentation\repo-builder-mfs",
    [string]$DestinationRoot = "$env:USERPROFILE\.codex\skills"
)

$ErrorActionPreference = "Stop"

$skillName = "repo-builder-mfs"
$destination = Join-Path $DestinationRoot $skillName
$sourceSkill = Join-Path $Source "SKILL.md"

if (-not (Test-Path -LiteralPath $sourceSkill)) {
    throw "Source skill is missing SKILL.md: $sourceSkill"
}

if (Test-Path -LiteralPath $destination) {
    throw "Destination already exists: $destination"
}

New-Item -ItemType Directory -Force -Path $DestinationRoot | Out-Null
Copy-Item -LiteralPath $Source -Destination $destination -Recurse

$installedSkill = Join-Path $destination "SKILL.md"
$content = Get-Content -Raw -LiteralPath $installedSkill -Encoding UTF8
$shortDescription = "Build or restructure repos, project folders, documentation libraries, and Obsidian vaults with professional layout, README indexes, linked documentation trees, GitHub and Obsidian-safe formatting, navigability audits, and a humanized documentation voice. Use for whole-repo organization, README creation or redesign, docs topology, folder index tables, header blocks, and Mikes_AI_Lab-style repository documentation."
$content = $content -replace '(?s)^---\s*name:\s*repo-builder-mfs\s*description:.*?\s*---', "---`nname: repo-builder-mfs`ndescription: $shortDescription`n---"
Set-Content -LiteralPath $installedSkill -Value $content -Encoding UTF8

Write-Host "Installed $skillName to $destination"
Write-Host "Restart Codex or start a new turn for the skill list to refresh."

