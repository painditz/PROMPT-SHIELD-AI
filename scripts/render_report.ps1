param(
    [string]$ProjectRoot = (Split-Path -Parent $PSScriptRoot)
)

# Optional Windows-only verification helper. This opens only the generated
# report in a hidden, dedicated Word instance and saves an internal review PDF.
$ErrorActionPreference = 'Stop'
$reportSource = Join-Path $ProjectRoot 'docs\PromptShield_Final_Project_Report.docx'
$reportReviewDirectory = Join-Path $ProjectRoot 'tmp\report-review\docx'
$reportReviewPDF = Join-Path $reportReviewDirectory 'PromptShield_Final_Project_Report_Word.pdf'
$reportTemporaryPDF = Join-Path ([System.IO.Path]::GetTempPath()) ('PromptShield-report-' + [guid]::NewGuid().ToString('N') + '.pdf')
New-Item -ItemType Directory -Path $reportReviewDirectory -Force | Out-Null
$reportWord = $null
$reportDocument = $null
try {
    $reportWord = New-Object -ComObject Word.Application
    Write-Output 'Created hidden Word renderer.'
    $reportWord.Visible = $false
    $reportWord.DisplayAlerts = 0
    $reportDocument = $reportWord.Documents.Open($reportSource, $false, $false)
    Write-Output 'Opened generated DOCX.'
    $reportDocument.Fields.Update() | Out-Null
    foreach ($reportTOC in $reportDocument.TablesOfContents) {
        $reportTOC.Update() | Out-Null
    }
    $reportDocument.Repaginate()
    $reportDocument.Save()
    Write-Output 'Updated contents and saved editable document.'
    Write-Output ('Word page count: ' + $reportDocument.ComputeStatistics(2))
    $reportDocument.ExportAsFixedFormat($reportTemporaryPDF, 17, $false, 0, 0, 1, 1, 0, $false, $false, 0, $false, $true, $false)
    Copy-Item -LiteralPath $reportTemporaryPDF -Destination $reportReviewPDF
    Remove-Item -LiteralPath $reportTemporaryPDF
    Write-Output $reportReviewPDF
}
finally {
    if ($null -ne $reportDocument) {
        $reportDocument.Close(0)
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($reportDocument) | Out-Null
    }
    if ($null -ne $reportWord) {
        $reportWord.Quit()
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($reportWord) | Out-Null
    }
}
