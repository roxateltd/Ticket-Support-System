#!/bin/bash

# ============================================================================
# QUICK REFERENCE CARD - TICKET SUPPORT SYSTEM FIX
# ============================================================================

cat << 'EOF'

╔══════════════════════════════════════════════════════════════════════════╗
║                       🎯 QUICK REFERENCE CARD                           ║
║              Ticket Support System - 502 Gateway Error Fix               ║
╚══════════════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔴 THE PROBLEM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  User visits: https://tickets.aqlaan.com/
  
  What happens:
    ✓ User's browser connects to Nginx reverse proxy
    ✗ Nginx tries to proxy to localhost:8000
    ✗ Nothing is listening on port 8000
    ✗ Result: 502 Bad Gateway

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ THE SOLUTION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Start FastAPI application on port 8000

  Status locally:
    ✓ App is running on PID 1224071
    ✓ Port 8000 is listening
    ✓ http://localhost:8000/ works
    ✓ http://localhost:8000/docs works

  Status on production (aqlaan.com):
    ✗ App is not running (needs deployment)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📂 FILES CREATED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  /home/sami/Desktop/Ticket\ Support/
    
    📄 FIX_SUMMARY.md
       → Complete analysis of the problem and solutions
       → Troubleshooting guide
       → Architecture diagrams

    📄 STATUS_REPORT.md
       → Current deployment status
       → Detailed checklist for production
       → Root cause analysis

    📄 PRODUCTION_DEPLOY.sh
       → Copy/paste deployment commands
       → Step-by-step instructions for server
       → Both Docker and native Python options

    📄 setup_nginx.sh
       → Nginx configuration helper
       → SSL certificate setup
       → Site enable/disable commands

    📄 start_native.sh
       → Native app startup script
       → No Docker required
       → Handles venv setup automatically

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 PRODUCTION DEPLOYMENT (30 minutes)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  STEP 1: Copy deployment script to server
  ─────────────────────────────────────────
    $ scp PRODUCTION_DEPLOY.sh root@aqlaan.com:/tmp/
    $ ssh root@aqlaan.com


  STEP 2: Run Docker deployment (RECOMMENDED)
  ────────────────────────────────────────────
    # On production server:
    cd /opt
    docker-compose up -d
    
    # Verify:
    curl http://localhost:8000/docs


  STEP 3: OR run Native Python deployment
  ────────────────────────────────────────
    # On production server:
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    
    # Start app in tmux or systemd:
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000


  STEP 4: Configure Nginx
  ───────────────────────
    sudo cp tickets.conf /etc/nginx/sites-available/
    sudo ln -sf /etc/nginx/sites-available/tickets.aqlaan.com \
                /etc/nginx/sites-enabled/
    sudo nginx -t
    sudo systemctl reload nginx


  STEP 5: Test
  ────────────
    curl https://tickets.aqlaan.com/
    # Should return: 200 OK with HTML dashboard


  STEP 6: Monitor
  ───────────────
    # View app logs
    docker-compose logs -f app
    
    # View nginx errors
    tail -f /var/log/nginx/tickets-error.log

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚡ QUICK COMMANDS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Test if app is running locally:
    $ curl http://localhost:8000/
    Expected: <html>...</html> (dashboard page)

  Check if port 8000 is listening:
    $ netstat -tlnp | grep 8000
    or
    $ ss -tlnp | grep 8000

  View running app process:
    $ ps aux | grep uvicorn

  Stop the app:
    $ pkill -f uvicorn

  Start the app:
    $ source /home/sami/Desktop/Ticket\ Support/.venv/bin/activate
    $ cd /home/sami/Desktop/Ticket\ Support/HR-Support-System/Ticket-Support-System
    $ python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

  View app logs:
    $ tail -f /home/sami/Desktop/Ticket\ Support/HR-Support-System/Ticket-Support-System/logs/app.log

  Test Nginx:
    $ curl -I https://tickets.aqlaan.com/
    Expected: HTTP/1.1 200 OK

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 KEY CONCEPTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Nginx (Port 80/443):
    • Reverse proxy
    • Handles HTTPS/TLS
    • Routes requests to backend

  FastAPI (Port 8000):
    • Backend application
    • Serves API and web pages
    • Must be running for Nginx to proxy

  502 Bad Gateway:
    • Nginx error when backend is unreachable
    • Means app on port 8000 is not responding
    • Fix: Start the application

  SQLite:
    • Embedded database
    • Stores in ./tickets.db
    • No server setup needed

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 STATUS MATRIX
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Local (hplaptap):
    FastAPI App:     ✅ RUNNING (PID 1224071)
    Port 8000:       ✅ LISTENING
    Dashboard:       ✅ WORKING
    API Docs:        ✅ AVAILABLE

  Production (aqlaan.com - 82.29.180.179):
    Nginx:           ✅ RUNNING
    FastAPI App:     ❌ NOT DEPLOYED
    Database:        ⏳ NEEDS SETUP
    Website:         ⚠️ 502 ERROR

  Fix Status:
    Problem Identified:   ✅ DONE
    Local Testing:        ✅ DONE
    Documentation:        ✅ DONE
    Production Deploy:    ⏳ TODO

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 NEXT STEPS (In Order)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  [ ] 1. SSH into production server
         $ ssh root@aqlaan.com

  [ ] 2. Choose deployment method:
         a) Docker (faster, cleaner) - RECOMMENDED
         b) Native Python (simpler setup)

  [ ] 3. Deploy application
         - Copy PRODUCTION_DEPLOY.sh
         - Follow Step 2 or Step 3 sections

  [ ] 4. Configure Nginx (Step 4)

  [ ] 5. Test deployment
         $ curl https://tickets.aqlaan.com/
         Expected: 200 OK with HTML

  [ ] 6. Set up auto-restart
         - Systemd service
         - Or Docker restart policy

  [ ] 7. Monitor logs
         - Set up log rotation
         - Configure monitoring

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏱️ TIME ESTIMATE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Docker deployment:     10-15 minutes
  Native deployment:     15-25 minutes
  Nginx setup:           5 minutes
  Testing:               5 minutes
  ────────────────────────────────────
  Total:                 ~30 minutes

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📞 SUPPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Detailed Documentation:
    FIX_SUMMARY.md (architecture, troubleshooting)
    STATUS_REPORT.md (checklist, detailed steps)

  Deployment Commands:
    PRODUCTION_DEPLOY.sh (copy/paste ready)

  Startup Scripts:
    start_native.sh (local development)

  Configuration:
    setup_nginx.sh (nginx helper)
    tickets.conf (nginx config file)

╔══════════════════════════════════════════════════════════════════════════╗
║                 ✨ Ready for Production Deployment ✨                     ║
║             Issue: 502 Bad Gateway → Solution: Run the app              ║
╚══════════════════════════════════════════════════════════════════════════╝

EOF
