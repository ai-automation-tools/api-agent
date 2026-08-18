#Requires -Version 7
<#
.SYNOPSIS
    UserPromptSubmit hook — injects today's real date into context.

.DESCRIPTION
    A full-stack agent reasons about dependency versions, deprecation windows,
    CVE dates, and "is this API current" constantly, and it has a training cutoff
    with no reliable clock. Left to itself it anchors on its cutoff — recommending
    a package version that shipped a year ago, or calling a current API deprecated.
    Feeding it the real date lets it size how stale its own knowledge might be and
    reach for context7 / docs when the gap matters.

    Emitting text on stdout from a UserPromptSubmit hook adds it to the context
    for that turn. Exit 0 = allow the prompt through.

.NOTES
    Registered in .claude/settings.json under hooks.UserPromptSubmit.
    Reads the hook payload from stdin but does not need it; we drain stdin
    anyway so the harness never blocks on an unread pipe.
#>

$ErrorActionPreference = 'Stop'

# Drain stdin (the hook JSON payload). We don't need it, but leaving it unread
# can stall the caller on some shells.
$null = $input | Out-String

$today = Get-Date
Write-Output ("Today's real date is {0} ({1}). Use it when reasoning about dependency versions, deprecations, and whether your knowledge may be stale — do not guess the date." -f `
    $today.ToString('yyyy-MM-dd'), $today.ToString('dddd'))

exit 0
