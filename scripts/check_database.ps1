<#
check_database.ps1 — SQL Server 直连验证脚本

验证内容：
  1. 数据库可连接、表齐全、有测试数据
  2. 各业务查询 SQL 可执行并返回正确列名
  3. 增删改 SQL 可执行（事务包裹，最后回滚，不污染数据）

用法：
  powershell -ExecutionPolicy Bypass -File check_database.ps1 [-Database BaseballDb]
#>
param(
    [string]$Database = "BaseballDb",
    [string]$Server = ".\SQLEXPRESS"
)

$connStr = "Data Source=$Server;database=$Database;integrated security=yes;Connect Timeout=5"

function Exec-Scalar($sql, $conn, $tran) {
    $c = $conn.CreateCommand()
    if ($tran) { $c.Transaction = $tran }
    $c.CommandText = $sql
    return $c.ExecuteScalar()
}

Write-Host "=========================================="
Write-Host "数据库直连验证报告"
Write-Host "=========================================="

try {
    $conn = New-Object System.Data.SqlClient.SqlConnection($connStr)
    $conn.Open()
    Write-Host "连接成功: $Database @ $Server"
} catch {
    Write-Host "连接失败: $($_.Exception.Message)"
    exit 1
}

# 1. 表与数据量
Write-Host "`n--- 1. 表与数据量 ---"
$cmd = $conn.CreateCommand()
$cmd.CommandText = "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME"
$r = $cmd.ExecuteReader()
$tables = @()
while ($r.Read()) { $tables += $r[0] }
$r.Close()
Write-Host "  表清单: $($tables -join ', ')"
foreach ($t in @('users','categories','equipment','borrow_records','borrow_log')) {
    if ($tables -contains $t) {
        $cnt = Exec-Scalar "select count(*) from $t" $conn $null
        Write-Host "  [$t] 行数=$cnt"
    } else {
        Write-Host "  [$t] 表不存在（按主题可能改名，忽略）"
    }
}

# 2. 查询 SQL（列名示例，按实际主题调整）
Write-Host "`n--- 2. 查询 SQL 列名 ---"
$queries = @(
    @{Name='主界面流水'; Sql="select top 1 l.id, l.username, l.operation, l.amount, l.op_time from borrow_log l"},
    @{Name='分类'; Sql="select top 1 id, category_name, description from categories"},
    @{Name='用户'; Sql="select top 1 username, password, role, real_name, gender, phone, email from users"},
    @{Name='器材'; Sql="select top 1 e.id, e.name, c.category_name, e.brand, e.spec, e.price, e.deposit, e.stock, e.status from equipment e join categories c on e.category_id=c.id"},
    @{Name='借用明细'; Sql="select top 1 r.id, r.username, e.name, r.quantity, r.borrow_date, r.return_date, r.status, r.fee from borrow_records r join equipment e on r.equipment_id=e.id"}
)
foreach ($q in $queries) {
    try {
        $c = $conn.CreateCommand(); $c.CommandText = $q.Sql
        $da = New-Object System.Data.SqlClient.SqlDataAdapter($c)
        $dt = New-Object System.Data.DataTable
        $da.Fill($dt) | Out-Null
        Write-Host "  $($q.Name): [$($dt.Columns.ColumnName -join ',')]"
    } catch {
        Write-Host "  $($q.Name): 执行失败 - $($_.Exception.Message)"
    }
}

# 3. 增删改（事务回滚）
Write-Host "`n--- 3. 增删改业务（事务回滚，不污染数据）---"
$tran = $conn.BeginTransaction()
try {
    $r1 = Exec-Scalar "select top 1 id from equipment where stock>0" $conn $tran
    if ($r1) {
        Write-Host "  借出测试: 目标器材=$r1"
        $c = $conn.CreateCommand(); $c.Transaction = $tran
        $c.CommandText = "update equipment set stock=stock-1 where id=$r1"
        $aff = $c.ExecuteNonQuery()
        Write-Host "  库存扣减影响行数=$aff"
    }
    $tran.Rollback()
    Write-Host "  已回滚，数据未改变"
} catch {
    Write-Host "  测试出错: $($_.Exception.Message)"
    try { $tran.Rollback() } catch {}
}
$conn.Close()
Write-Host "`n=========================================="
Write-Host "验证完成。请人工比对列名与 DataPropertyName。"
Write-Host "=========================================="
