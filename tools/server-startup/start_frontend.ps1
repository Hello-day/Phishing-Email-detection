# 启动智能安全策略中心前端服务  
# Intelligent Security Policy Center - Frontend Startup Script

Write-Host "🚀 启动智能安全策略中心前端服务..." -ForegroundColor Green
Write-Host "Starting Intelligent Security Policy Center Frontend..." -ForegroundColor Green

try {
    # 切换到前端目录
    Set-Location -Path "D:\zxy\AIZY\5238\frontend" -ErrorAction Stop
    Write-Host "✅ 已切换到前端目录" -ForegroundColor Yellow
    
    # 检查node_modules是否存在
    if (-not (Test-Path "node_modules")) {
        Write-Host "📦 安装依赖包..." -ForegroundColor Cyan
        npm install
    }
    
    # 启动开发服务器
    Write-Host "🌐 启动Vue.js开发服务器..." -ForegroundColor Magenta
    Write-Host "📡 服务地址: http://localhost:3000" -ForegroundColor White
    Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Red
    Write-Host "----------------------------------------" -ForegroundColor DarkGray
    
    # 启动服务
    npm run dev
    
} catch {
    Write-Host "❌ 启动失败: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "请检查:" -ForegroundColor Yellow
    Write-Host "  1. Node.js是否已安装" -ForegroundColor White
    Write-Host "  2. npm是否可用" -ForegroundColor White
    Write-Host "  3. 项目路径是否正确" -ForegroundColor White
    pause
} 