$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $sqlPath = Join-Path $PSScriptRoot 'build/catalogue.sql'
    if (!(Test-Path -LiteralPath $sqlPath)) { throw 'Run build.py to generate the catalogue import first.' }
    function Invoke-Wrangler {
        & npx.cmd --yes wrangler@4 @args
        if ($LASTEXITCODE -ne 0) { throw 'Wrangler did not complete the command.' }
    }
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $sqlPath).Hash.Substring(0,12).ToLowerInvariant()
    $dbName = "aada-catalogue-$hash"
    $file = Join-Path $PSScriptRoot 'wrangler.deploy.jsonc'
    $config = Get-Content -Raw -LiteralPath 'wrangler.jsonc' | ConvertFrom-Json
    $list = (Invoke-Wrangler d1 list --json | Out-String) | ConvertFrom-Json
    $database = @($list | Where-Object name -eq $dbName)[0]
    if (!$database) {
        Invoke-Wrangler d1 create $dbName --no-update-config
        $list = (Invoke-Wrangler d1 list --json | Out-String) | ConvertFrom-Json
        $database = @($list | Where-Object name -eq $dbName)[0]
    }
    if (!$database.uuid) { throw 'Cloudflare did not return a database ID.' }
    $config.d1_databases = @(@{ binding='DB'; database_name=$dbName; database_id=$database.uuid })
    [IO.File]::WriteAllText($file, ($config | ConvertTo-Json -Depth 8))
    $state = (Invoke-Wrangler d1 execute DB --remote --config $file --command "SELECT name FROM sqlite_master WHERE name='catalogue'" --json | Out-String) | ConvertFrom-Json
    if (!$state[0].results) { Invoke-Wrangler d1 execute DB --remote --config $file --file $sqlPath --yes }
    $check = (Invoke-Wrangler d1 execute DB --remote --config $file --command 'SELECT count(*) AS records FROM catalogue JOIN descriptions USING(artefact_key)' --json | Out-String) | ConvertFrom-Json
    if ($check[0].results[0].records -ne 33660) { throw 'Remote catalogue validation failed.' }
    Invoke-Wrangler deploy --config $file
} finally { Pop-Location }
