# Setup Guide - Complete GitOps Flow

מדריך מלא להקמת GitOps pipeline עם ArgoCD

## תמונה כללית

יש לך עכשיו **2 repositories**:

1. **Helm Repo** (`c1602-argocd/`) - ההגדרות של Kubernetes
2. **Microservice Repo** (`my-microservice/`) - קוד האפליקציה

## שלב 1: הגדרת Docker Hub

### 1.1 צור חשבון Docker Hub (אם אין)
- היכנס ל: https://hub.docker.com
- צור חשבון חינם

### 1.2 צור Access Token
1. Settings → Security → New Access Token
2. שם: `github-actions`
3. הרשאות: Read, Write, Delete
4. העתק את ה-token (לא תראה אותו שוב!)

---

## שלב 2: הגדרת GitHub - Microservice Repo

### 2.1 צור Repository חדש ב-GitHub
```
שם: my-microservice
תיאור: Python Flask microservice
Public/Private: לבחירתך
```

### 2.2 הוסף Secrets לRepository

Settings → Secrets and variables → Actions → New repository secret

צור **3 secrets**:

| שם | ערך | הסבר |
|----|-----|------|
| `DOCKER_USERNAME` | שם המשתמש שלך ב-Docker Hub | למשל: `itamardavideliyahu` |
| `DOCKER_PASSWORD` | ה-Access Token מ-Docker Hub | מהשלב 1.2 |
| `HELM_REPO_TOKEN` | GitHub Personal Access Token | ראה שלב 2.3 |

### 2.3 צור GitHub Personal Access Token

1. GitHub → Settings (user settings, לא repo)
2. Developer settings → Personal access tokens → Tokens (classic)
3. Generate new token (classic)
4. שם: `helm-repo-access`
5. Select scopes: ✅ `repo` (full control of private repositories)
6. Generate token
7. העתק את ה-token
8. שים אותו ב-Secret `HELM_REPO_TOKEN`

---

## שלב 3: Push Microservice ל-GitHub

```powershell
# עבור לתיקיית המיקרוסרוויס
cd C:\Users\Admin\Desktop\WORK\DevOpsExperts\my-microservice

# אתחול Git
git init
git add .
git commit -m "Initial microservice setup"

# חיבור ל-GitHub (החלף USERNAME)
git remote add origin https://github.com/YOUR-USERNAME/my-microservice.git
git branch -M main
git push -u origin main
```

**GitHub Actions יתחיל לרוץ אוטומטית!** 🚀

---

## שלב 4: עדכון Helm Repo (אם צריך)

ה-Helm repo שלך כבר ב-GitHub: `https://github.com/itamardavideliyahu-beep/Helms.git`

ודא ש:
1. יש branch `dev` (או שנה את `targetRevision` ב-`dev-app.yaml` ל-`main`)
2. הקבצים מעודכנים

```powershell
cd C:\Users\Admin\Desktop\WORK\DevOpsExperts\c1602-argocd

# בדוק branch
git branch

# אם אתה על main ורוצה dev:
git checkout -b dev
git push -u origin dev

# או פשוט push את מה שיש:
git add .
git commit -m "Update values-dev.yaml for microservice"
git push
```

---

## שלב 5: פריסת Application ב-ArgoCD

```powershell
# ודא שArgoCD רץ
kubectl get pods -n argocd

# פרוס את ה-Application
kubectl apply -f C:\Users\Admin\Desktop\WORK\DevOpsExperts\c1602-argocd\argocd\dev-app.yaml

# בדוק שנוצר
kubectl get applications -n argocd
```

---

## שלב 6: גישה ל-ArgoCD UI

### Terminal 1 - Port Forward
```powershell
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

השאר את החלון פתוח!

### Terminal 2 - קבל סיסמה
```powershell
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | ForEach-Object { [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($_)) }
```

### דפדפן
1. פתח: https://localhost:8080
2. התחבר:
   - Username: `admin`
   - Password: מהפקודה למעלה

---

## שלב 7: בדיקה שהכל עובד

### ב-ArgoCD UI אתה אמור לראות:

- Application: `myapp-dev`
- Status: `Synced` (ירוק)
- Health: `Healthy` (ירוק)

### בדוק ב-Kubernetes:

```powershell
# בדוק שה-namespace נוצר
kubectl get ns dev

# בדוק את ה-pods
kubectl get pods -n dev

# בדוק את ה-service
kubectl get svc -n dev
```

### גישה לאפליקציה:

```powershell
# Port forward לאפליקציה
kubectl port-forward svc/myapp-dev-myapp-chart -n dev 8081:80
```

פתח בדפדפן: http://localhost:8081

אתה אמור לראות:
```json
{
  "message": "Hello from my microservice!",
  "version": "1.0.0",
  "hostname": "myapp-dev-..."
}
```

---

## שלב 8: בדיקת GitOps Flow (הקסם!)

### עשה שינוי באפליקציה:

```powershell
cd C:\Users\Admin\Desktop\WORK\DevOpsExperts\my-microservice
```

ערוך את `src/app.py` - שנה את ההודעה:
```python
'message': 'Hello from my UPDATED microservice! v2.0',
```

### Push:
```bash
git add src/app.py
git commit -m "Update message to v2.0"
git push
```

### מה יקרה (אוטומטית!):
1. ✅ GitHub Actions יתחיל לרוץ
2. ✅ יבנה Docker image עם tag חדש
3. ✅ יעלה את ה-image ל-Docker Hub
4. ✅ יעדכן את `values-dev.yaml` ב-Helm repo
5. ✅ ArgoCD יזהה שינוי
6. ✅ ArgoCD יעשה sync אוטומטי
7. ✅ Kubernetes יעדכן את ה-pods

תוך **2-3 דקות** תראה את השינוי באפליקציה!

---

## Troubleshooting

### GitHub Action נכשל?
- בדוק שכל ה-Secrets מוגדרים נכון
- בדוק logs ב-GitHub Actions tab

### ArgoCD לא מסנכרן?
```powershell
# בדוק סטטוס
kubectl get application myapp-dev -n argocd -o yaml

# סנכרן ידנית
kubectl patch application myapp-dev -n argocd --type merge -p '{"metadata":{"annotations":{"argocd.argoproj.io/refresh":"hard"}}}'
```

### Pods לא עולים?
```powershell
# בדוק logs
kubectl logs -n dev -l app.kubernetes.io/name=myapp-chart

# בדוק events
kubectl get events -n dev --sort-by='.lastTimestamp'
```

---

## סיכום - מה יש לך עכשיו

✅ Microservice ב-Python Flask  
✅ Dockerfile לבניית image  
✅ GitHub Actions לCI/CD  
✅ Helm Charts לפריסה  
✅ ArgoCD לניהול GitOps  
✅ Flow אוטומטי מקצה לקצה  

**זה GitOps מלא! 🎉**
