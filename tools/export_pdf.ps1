# Export the idea document and pilot plan (the final deck PDF is made by the team) to PDF with Microsoft Word and PowerPoint, for checking layout.
$root = Split-Path -Parent $PSScriptRoot
$docs = Join-Path $root "docs"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$d = $word.Documents.Open((Join-Path $docs "Safe_Crossing_Idea.docx"))
$d.SaveAs([ref](Join-Path $docs "Safe_Crossing_Idea.pdf"), [ref]17)
$d.Close()
$d = $word.Documents.Open((Join-Path $docs "Safe_Crossing_Pilot_Plan.docx"))
$d.SaveAs([ref](Join-Path $docs "Safe_Crossing_Pilot_Plan.pdf"), [ref]17)
$d.Close()
$word.Quit()
Write-Output "exported"
