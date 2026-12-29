$Host.UI.RawUI.WindowTitle = "Notes Template GUI Helper"
Write-Host "Launching Notes Template GUI..."
Write-Host ""
Write-Host "Please keep this window open. Closing it will close the program." -ForegroundColor Yellow

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

# Separate this window from PowerShell on the taskbar (must run before the form is shown)
Add-Type -Namespace Win32 -Name Taskbar -MemberDefinition @'
[DllImport("shell32.dll")]
public static extern int SetCurrentProcessExplicitAppUserModelID([MarshalAs(UnmanagedType.LPWStr)] string appId);
'@
[void][Win32.Taskbar]::SetCurrentProcessExplicitAppUserModelID("DDRZools.NotesTemplateGUI")

$logDir    = "C:\DDRTools\log"
$inputFile = Join-Path $logDir "persist.log"

if (-not (Test-Path -LiteralPath $inputFile -PathType Leaf)) {
    New-Item -Path $inputFile -ItemType File -Force | Out-Null
}

# Section headings and their fields. Add to these as needed.
$sections = [ordered]@{
    "Work order"   = "Work Order"
    "Quality Care" = "QC Plan", "QC Serial", "QC Machine Name", "Quality Care Email", "Trend Micro ProdKey"
    "Email"        = "Email 1", "Email 1 PW", "Email 2", "Email 2 PW"
    "Carbonite"    = "Computer Nickname", "Carb Email", "Carb PW", "Carb Serial", "Carb Key"
    "Microsoft"    = "MS Email", "MS PW", "Office Plan", "Office Key"
}

$accent = [System.Drawing.Color]::FromArgb(206, 49, 56)
$paper  = [System.Drawing.Color]::White
$footBg = [System.Drawing.Color]::FromArgb(240, 242, 245)
$deselectedColor = [System.Drawing.Color]::Gray

$form = New-Object System.Windows.Forms.Form
$form.Text = "Notes Template GUI"
$screenHeight = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea.Height
$form.ClientSize = New-Object System.Drawing.Size(540, [Math]::Min(720, $screenHeight - 60))
$form.MinimumSize = New-Object System.Drawing.Size(520, 400)
$form.StartPosition = "CenterScreen"
$form.MaximizeBox = $false
$form.BackColor = $paper
$form.Font = New-Object System.Drawing.Font("Segoe UI", 10)
# Custom icon: put notes.ico next to this script (falls back to the msra icon)
$iconPath = Join-Path $PSScriptRoot "zools-notesgui.ico"
if (Test-Path -LiteralPath $iconPath) {
    $form.Icon = New-Object System.Drawing.Icon($iconPath)
} else {
    $form.Icon = [System.Drawing.Icon]::ExtractAssociatedIcon("$env:WINDIR\System32\msra.exe")
}

# Scrolling body
$body = New-Object System.Windows.Forms.Panel
$body.Dock = "Fill"
$body.AutoScroll = $true
$body.Padding = New-Object System.Windows.Forms.Padding(24, 8, 24, 16)

$table = New-Object System.Windows.Forms.TableLayoutPanel
$table.Dock = "Top"
$table.AutoSize = $true
$table.ColumnCount = 2
[void]$table.ColumnStyles.Add((New-Object System.Windows.Forms.ColumnStyle("Absolute", 160)))
[void]$table.ColumnStyles.Add((New-Object System.Windows.Forms.ColumnStyle("Percent", 100)))
$body.Controls.Add($table)

# Tabs that switch sections on and off (only Quality Care starts on)
$tabBar = New-Object System.Windows.Forms.FlowLayoutPanel
$tabBar.Dock = "Top"
$tabBar.Height = 48
$tabBar.Padding = New-Object System.Windows.Forms.Padding(20, 8, 0, 0)
$tabBar.BackColor = $footBg
$tabs = @{}

$textBoxes = @{}
foreach ($section in $sections.Keys) {
    $heading = New-Object System.Windows.Forms.Label
    $heading.Text = $section
    $heading.Font = New-Object System.Drawing.Font("Segoe UI Semibold", 12)
    $heading.ForeColor = $accent
    $heading.AutoSize = $true
    $heading.Margin = New-Object System.Windows.Forms.Padding(0, 14, 0, 4)
    $table.Controls.Add($heading)
    $table.SetColumnSpan($heading, 2)
    $sectionControls = @($heading)

    foreach ($name in $sections[$section]) {
        $label = New-Object System.Windows.Forms.Label
        $label.Text = $name
        $label.AutoSize = $true
        $label.Anchor = "Left"

        $box = New-Object System.Windows.Forms.TextBox
        $box.Anchor = "Left, Right"
        $box.BorderStyle = "FixedSingle"
        $box.Margin = New-Object System.Windows.Forms.Padding(3, 4, 3, 4)

        $table.Controls.Add($label)
        $table.Controls.Add($box)
        $textBoxes[$name] = $box
        $sectionControls += $label, $box
    }

    # Work order is always needed, so it gets no tab
    if ($section -ne "Work order") {
        $tab = New-Object System.Windows.Forms.CheckBox
        $tab.Text = $section
        $tab.Appearance = "Button"
        $tab.FlatStyle = "Flat"
        $tab.TextAlign = "MiddleCenter"
        $tab.Size = New-Object System.Drawing.Size(112, 32)
        $tab.Checked = $true
        $tab.BackColor = $accent
        $tab.ForeColor = $paper
        $tab.FlatAppearance.CheckedBackColor = $accent
        $tab.Tag = $sectionControls
        $tab.Add_CheckedChanged({
            if ($this.Checked) {
                $this.BackColor = $accent
                $this.ForeColor = $paper
            } else {
                $this.BackColor = $paper
                $this.ForeColor = $deselectedColor
            }
            foreach ($control in $this.Tag) { $control.Enabled = $this.Checked }
        })
        # Set after the handler is attached so the starting state is applied
        $tab.Checked = ($section -eq "Quality Care")
        $tabBar.Controls.Add($tab)
        $tabs[$section] = $tab
    }
}

# Header
$header = New-Object System.Windows.Forms.Label
$header.Text = "Notes Template GUI"
$header.Dock = "Top"
$header.Height = 60
$header.Padding = New-Object System.Windows.Forms.Padding(20, 0, 0, 0)
$header.TextAlign = "MiddleLeft"
$header.Font = New-Object System.Drawing.Font("Segoe UI Semibold", 16)
$header.BackColor = $accent
$header.ForeColor = $paper

# Footer buttons
$footer = New-Object System.Windows.Forms.FlowLayoutPanel
$footer.Dock = "Bottom"
$footer.Height = 64
$footer.FlowDirection = "RightToLeft"
$footer.Padding = New-Object System.Windows.Forms.Padding(12)
$footer.BackColor = $footBg

function New-FlatButton($text, $back, $fore, $result) {
    $button = New-Object System.Windows.Forms.Button
    $button.Text = $text
    $button.Size = New-Object System.Drawing.Size(120, 36)
    $button.FlatStyle = "Flat"
    $button.BackColor = $back
    $button.ForeColor = $fore
    $button.DialogResult = $result
    return $button
}

$saveButton = New-FlatButton "Save notes" $accent $paper "OK"
$exitButton = New-FlatButton "Exit" $paper $accent "Cancel"
$footer.Controls.AddRange(@($saveButton, $exitButton))
$form.CancelButton = $exitButton

# Order matters: the Fill panel goes in first
$form.Controls.AddRange(@($body, $tabBar, $header, $footer))
$form.Add_Shown({ $textBoxes["Work Order"].Focus() })

# Only the Save button writes anything
if ($form.ShowDialog() -ne "OK") { exit 0 }

$v = @{}
foreach ($name in $textBoxes.Keys) { $v[$name] = $textBoxes[$name].Text }
$currentDate = Get-Date -Format "MM/dd/yyyy"

$line = "*****************************"

# One block of output per tab
$blocks = [ordered]@{
"Quality Care" = @"
Quality Care
QC Plan: $($v["QC Plan"])
QC Serial: $($v["QC Serial"])
QC Name: $($v["QC Machine Name"])
Email: $($v["Quality Care Email"])
Trend Micro AV Key: $($v["Trend Micro ProdKey"])
"@
"Email" = @"
Email(s)
EM 1: $($v["Email 1"])
EM 1 PW: $($v["Email 1 PW"])
EM 2: $($v["Email 2"])
EM 2 PW: $($v["Email 2 PW"])
"@
"Carbonite" = @"
Carbonite
Computer Nickname: $($v["Computer Nickname"])
Email: $($v["Carb Email"])
Carb PW: $($v["Carb PW"])
Serial: $($v["Carb Serial"])
Key: $($v["Carb Key"])
"@
"Microsoft" = @"
MS Account
Email: $($v["MS Email"])
PW: $($v["MS PW"])
Office Plan: $($v["Office Plan"])
Office Key: $($v["Office Key"])
"@
}

$parts = @("Product Keys `r`n(modified as of WO#$($v["Work Order"]) ($currentDate))")
foreach ($section in $blocks.Keys) {
    if ($tabs[$section].Checked) { $parts += $blocks[$section] }
    else { $parts += ($blocks[$section] -split "`r?`n")[0] + "`r`nN/A" }
}
$parts += "Other Accounts`r`n..."
$entry = "$line`r`n" + ($parts -join "`r`n$line`r`n") + "`r`n$line"

try {
    $ErrorActionPreference = "Stop"

    $timestamp = Get-Date -Format "yyyy-MM-dd_HHmmss_fff"
    Copy-Item -LiteralPath $inputFile -Destination (Join-Path $logDir "persist-backup-$timestamp.log")

    $originalText = ""
    $base64 = Get-Content -LiteralPath $inputFile -Raw
    if (-not [string]::IsNullOrWhiteSpace($base64)) {
        $originalText = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($base64)) + "`r`n"
    }

    $bytes = [Text.Encoding]::UTF8.GetBytes($originalText + $entry)
    [IO.File]::WriteAllText($inputFile, [Convert]::ToBase64String($bytes))
    [void][System.Windows.Forms.MessageBox]::Show("Notes saved.", "Notes Template GUI")
}
catch {
    [void][System.Windows.Forms.MessageBox]::Show("Notes were not saved:`n$($_.Exception.Message)", "Notes Template GUI")
    exit 1
}