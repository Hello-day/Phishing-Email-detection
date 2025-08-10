# 同时启动前端和后端服务
# Intelligent Security Policy Center - Complete System Startup

Write-Host "🛡️ 智能安全策略中心 - 完整系统启动" -ForegroundColor Green
Write-Host "Intelligent Security Policy Center - Complete System Startup" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor DarkGray

# 检查必要的软件
Write-Host "🔍 检查系统要求..." -ForegroundColor Cyan

# 检查Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python 未安装或不在PATH中" -ForegroundColor Red
    exit 1
}

# 检查Node.js
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✅ Node.js: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js 未安装或不在PATH中" -ForegroundColor Red
    exit 1
}

Write-Host "============================================" -ForegroundColor DarkGray

# 启动后端（在新窗口中）
Write-Host "🚀 启动后端服务..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-File", "start_backend.ps1"

# 等待2秒让后端启动
Start-Sleep -Seconds 2

# 启动前端（在新窗口中）  
Write-Host "🚀 启动前端服务..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-File", "start_frontend.ps1"

Write-Host "============================================" -ForegroundColor DarkGray
Write-Host "✅ 系统启动完成！" -ForegroundColor Green
Write-Host "🌐 前端地址: http://localhost:3000" -ForegroundColor White
Write-Host "📡 后端地址: http://127.0.0.1:8000" -ForegroundColor White
Write-Host "📚 API文档: http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host "============================================" -ForegroundColor DarkGray

# 显示登录信息
Write-Host "🔐 可用登录账户:" -ForegroundColor Cyan
Write-Host "   超级管理员: superadmin@security-center.com / superadmin123" -ForegroundColor White
Write-Host "   系统管理员: admin@security-center.com / admin123" -ForegroundColor White
Write-Host "   安全分析师: analyst@security-center.com / analyst123" -ForegroundColor White
Write-Host "   测试用户1: user1@example.com / user123" -ForegroundColor White
Write-Host "   测试用户2: user2@example.com / user123" -ForegroundColor White

Write-Host "`n按任意键退出..." -ForegroundColor DarkGray
pause 