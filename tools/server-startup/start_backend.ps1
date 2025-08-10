# 启动智能安全策略中心后端服务
# Intelligent Security Policy Center - Backend Startup Script

Write-Host "🚀 启动智能安全策略中心后端服务..." -ForegroundColor Green
Write-Host "Starting Intelligent Security Policy Center Backend..." -ForegroundColor Green

try {
    # 切换到后端目录
    Set-Location -Path "D:\zxy\AIZY\5238\backend" -ErrorAction Stop
    Write-Host "✅ 已切换到后端目录" -ForegroundColor Yellow
    
    # 激活虚拟环境（如果存在）
    if (Test-Path "venv\Scripts\Activate.ps1") {
        Write-Host "🔧 激活虚拟环境..." -ForegroundColor Cyan
        & "venv\Scripts\Activate.ps1"
    }
    
    # 启动FastAPI服务器
    Write-Host "🌐 启动FastAPI服务器..." -ForegroundColor Magenta
    Write-Host "📡 服务地址: http://127.0.0.1:8000" -ForegroundColor White
    Write-Host "📚 API文档: http://127.0.0.1:8000/docs" -ForegroundColor White
    Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Red
    Write-Host "----------------------------------------" -ForegroundColor DarkGray
    
    # 启动服务（从backend目录启动，解决模块导入问题）
    python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
    
} catch {
    Write-Host "❌ 启动失败: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "请检查:" -ForegroundColor Yellow
    Write-Host "  1. Python是否已安装" -ForegroundColor White
    Write-Host "  2. 依赖包是否已安装 (pip install -r requirements.txt)" -ForegroundColor White
    Write-Host "  3. 项目路径是否正确" -ForegroundColor White
    pause
} 