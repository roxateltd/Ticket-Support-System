# 🔧 Fix: Configure DNS for tickets.aqlaan.com

## ✅ Current Status

- **FastAPI App**: ✅ Running on port 9001
- **PostgreSQL**: ✅ Running on port 5432
- **Nginx**: ✅ Configured and listening on ports 80/443
- **SSL**: ✅ Self-signed certificate ready for Let's Encrypt
- **Reverse Proxy**: ✅ Routing to FastAPI correctly

## ❌ Why You're Getting Connection Refused

Your browser is trying to access `https://tickets.aqlaan.com/` but the DNS domain is not pointing to this server yet.

**Current Verification** (via localhost with Host header):
```bash
$ curl -k -H "Host: tickets.aqlaan.com" https://localhost/docs
# Returns: ✅ Ticket Support System - Swagger UI (SUCCESS)
```

## 🎯 Solution: Update DNS Records

You need to add an **A record** in your DNS provider (wherever you manage aqlaan.com):

### DNS Record to Add:
```
Name:  tickets.aqlaan.com
Type:  A
Value: 82.29.180.179
TTL:   3600 (or default)
```

### Where to Configure:
- **If using cPanel/WHM**: Zone Editor → aqlaan.com
- **If using Cloudflare**: DNS panel → Add A record
- **If using GoDaddy**: DNS Management → Add record
- **If using AWS Route 53**: Hosted Zone → Create record
- **Any other host**: DNS Control Panel → Add A record

## 📋 Step-by-Step

1. **Log into your DNS provider**
2. **Find the DNS records for aqlaan.com**
3. **Add a new A record:**
   - Subdomain: `tickets`
   - Type: `A`
   - Value: `82.29.180.179`
4. **Save the record**
5. **Wait 5 minutes to 24 hours** for DNS propagation
6. **Test:** Try opening https://tickets.aqlaan.com in your browser

## 🧪 Test DNS Propagation

```bash
# Check if DNS is propagated:
nslookup tickets.aqlaan.com

# Should return:
# Server: ...
# Address: ... 82.29.180.179
```

## 🔐 What Happens After DNS Propagates

Once DNS is configured:
1. Browser connects to 82.29.180.179 (this server)
2. Nginx receives request for tickets.aqlaan.com
3. Nginx forwards to FastAPI on localhost:9001
4. FastAPI returns the API/docs
5. Browser can then request a **valid Let's Encrypt certificate** (replacing self-signed)

## ⚡ Current Testing (Until DNS is Ready)

You can still test the API while waiting for DNS:

```bash
# Direct access to port 9001:
http://aqlaan.com:9001/docs

# From command line:
curl -k https://localhost/docs \
  -H "Host: tickets.aqlaan.com"
```

## 📝 Automatic Certificate Upgrade

Once DNS is configured and propagates, certbot will:
1. **Automatically detect** the DNS is working
2. **Validate domain ownership** via HTTP-01 challenge
3. **Obtain valid Let's Encrypt certificate** (replacing self-signed)
4. **Auto-renew every 90 days** (scheduled with systemd timer)

No manual action needed - it's already scheduled!

## ✅ Verification Commands

After DNS is configured, verify with:

```bash
# Test HTTP → HTTPS redirect
curl -I http://tickets.aqlaan.com
# Should return: HTTP/1.1 301 (redirect to HTTPS)

# Test HTTPS (with self-signed cert warning)
curl -I https://tickets.aqlaan.com
# Should return: HTTP/1.1 200 (success)

# Get API docs
curl https://tickets.aqlaan.com/docs 2>/dev/null | grep title
# Should return: <title>Ticket Support System - Swagger UI</title>
```

---

## 🎯 Summary

| Component | Status | Next Step |
|-----------|--------|-----------|
| Nginx | ✅ Ready | Waiting for DNS |
| FastAPI | ✅ Ready | Waiting for DNS |
| PostgreSQL | ✅ Ready | N/A |
| SSL (self-signed) | ✅ Ready | Auto-upgrade after DNS |
| **DNS** | ❌ **NOT CONFIGURED** | **ADD A RECORD** |

**Once you add the DNS A record, everything will work automatically!**
