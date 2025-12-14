@echo off
REM Ticket Support System - Docker Quick Start Script (Windows)
REM Usage: docker-start.bat [command]

setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
set "PROJECT_NAME=ticket-support"

REM Commands
if "%1%"=="" goto help
if /i "%1%"=="start" goto start
if /i "%1%"=="stop" goto stop
if /i "%1%"=="restart" goto restart
if /i "%1%"=="status" goto status
if /i "%1%"=="logs" goto logs
if /i "%1%"=="clean" goto clean
if /i "%1%"=="seed" goto seed
if /i "%1%"=="bash" goto bash
if /i "%1%"=="db" goto database
if /i "%1%"=="database" goto database
if /i "%1%"=="build" goto build
if /i "%1%"=="help" goto help

echo Unknown command: %1%
goto help

:start
echo.
echo ===================================
echo Starting Ticket Support System
echo ===================================
echo.

docker-compose build
if errorlevel 1 (
    echo Error: Failed to build images
    exit /b 1
)

docker-compose up -d
if errorlevel 1 (
    echo Error: Failed to start services
    exit /b 1
)

timeout /t 5 /nobreak

echo.
echo ===================================
echo Services Started Successfully!
echo ===================================
echo.
echo Web Application: http://localhost:8000
echo API Docs (Swagger): http://localhost:8000/docs
echo Nginx Reverse Proxy: http://localhost
echo PostgreSQL: localhost:5432
echo.
echo Default Credentials:
echo Username: admin
echo Password: admin123
echo.
docker-compose ps
goto end

:stop
echo.
echo ===================================
echo Stopping Services
echo ===================================
echo.
docker-compose stop
goto end

:restart
echo.
echo ===================================
echo Restarting Services
echo ===================================
echo.
docker-compose restart
goto end

:status
echo.
echo ===================================
echo Service Status
echo ===================================
echo.
docker-compose ps
goto end

:logs
echo.
echo ===================================
echo Viewing Logs (Press Ctrl+C to stop)
echo ===================================
echo.
docker-compose logs -f %2%
goto end

:clean
echo.
echo ===================================
echo Cleaning Up
echo ===================================
echo.
echo This will remove all containers and volumes.
set /p "confirm=Are you sure? (yes/no): "
if /i "%confirm%"=="yes" (
    docker-compose down -v
    echo All containers and volumes removed
) else (
    echo Cleanup cancelled
)
goto end

:seed
echo.
echo ===================================
echo Seeding Admin User
echo ===================================
echo.
docker-compose exec app python seed_admin.py
goto end

:bash
echo.
echo ===================================
echo Accessing App Container
echo ===================================
echo.
docker-compose exec app bash
goto end

:database
echo.
echo ===================================
echo Accessing PostgreSQL
echo ===================================
echo.
docker-compose exec postgres psql -U husain -d ticket
goto end

:build
echo.
echo ===================================
echo Building Docker Images
echo ===================================
echo.
docker-compose build
goto end

:help
echo.
echo ===================================
echo Ticket Support System - Docker Help
echo ===================================
echo.
echo Usage: docker-start.bat [command]
echo.
echo Commands:
echo   start      - Build and start all services
echo   stop       - Stop all services
echo   restart    - Restart all services
echo   status     - Show service status
echo   logs       - View live logs
echo   clean      - Remove all containers and volumes
echo   seed       - Create admin user
echo   bash       - Access app container shell
echo   db         - Access PostgreSQL CLI
echo   build      - Build Docker images
echo   help       - Show this help message
echo.
echo Examples:
echo   docker-start.bat start              # Start everything
echo   docker-start.bat logs app           # View app logs
echo   docker-start.bat bash               # Access container shell
echo   docker-start.bat stop               # Stop all services
echo.
echo For more details, see DOCKER_GUIDE.md
echo.
goto end

:end
endlocal
