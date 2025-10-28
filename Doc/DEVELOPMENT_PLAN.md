# Plan de développement - Chess Coach AI MVP

## 📋 Phase 1: Setup Docker Infrastructure (Jours 1-2)

### Étapes de développement
1. **Créer la structure de projet**
   - Arborescence complète selon spec
   - Fichiers .gitignore et .dockerignore
   - Templates .env.example

2. **Configurer Docker Compose**
   - docker-compose.yml (base)
   - docker-compose.dev.yml (développement avec hot-reload)
   - docker-compose.prod.yml (production optimisée)

3. **Créer Dockerfile backend**
   - Base image: python:3.11-slim
   - Installation Stockfish
   - Configuration des dépendances

4. **Créer Dockerfile frontend**
   - Multi-stage build (Node + Nginx)
   - Configuration Nginx pour SPA
   - Optimisation des assets

5. **Configurer Nginx reverse proxy**
   - Routes /api → backend
   - Routes / → frontend
   - Headers CORS appropriés

### Tests Phase 1
```bash
# Test 1: Build des images
docker-compose build
# Succès: Toutes les images se construisent sans erreur

# Test 2: Démarrage des services
docker-compose up -d
# Succès: Tous les containers démarrent

# Test 3: Vérification santé des containers
docker-compose ps
# Succès: Tous les services sont "Up"

# Test 4: Test reverse proxy
curl http://localhost/health
# Succès: Réponse du backend via Nginx

# Test 5: Accès frontend
curl http://localhost/
# Succès: HTML de React servi

# Test 6: Limites mémoire
docker stats
# Succès: Consommation < 1.5GB total
```

---

## 🔧 Phase 2: Backend Core - FastAPI + Stockfish (Jours 3-4)

### Étapes de développement
1. **Structure FastAPI**
   - main.py avec endpoints de base
   - Routes: /health, /api/stats
   - Middleware CORS
   - Configuration logging

2. **Intégration Stockfish**
   - Service stockfish_engine.py
   - Fonction d'initialisation UCI
   - Analyse de position avec python-chess
   - Gestion mémoire (démarrage/arrêt)

3. **Configuration SQLite**
   - Modèles SQLAlchemy (games, analyses, exercises)
   - Script d'initialisation DB
   - Migrations basiques

4. **Service d'analyse**
   - Détection blunders (>300cp loss)
   - Détection mistakes (>100cp loss)
   - Détection inaccuracies (>50cp loss)
   - Export JSON des erreurs

### Tests Phase 2
```bash
# Test 1: Endpoint health check
curl http://localhost/api/health
# Succès: {"status": "ok", "stockfish": "available"}

# Test 2: Stockfish installation
docker exec chess-coach-backend stockfish
# Succès: Interface UCI répond

# Test 3: Analyse d'une position simple
curl -X POST http://localhost/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"}'
# Succès: Retourne évaluation + best move

# Test 4: Base de données
docker exec chess-coach-backend sqlite3 /data/chess_coach.db ".tables"
# Succès: Tables games, analyses, exercises présentes

# Test 5: Performance mémoire
docker stats chess-coach-backend
# Succès: RAM < 800MB pendant analyse

# Test 6: Analyse partie complète (PGN)
# Créer fichier test.pgn avec partie courte
# Succès: Détecte erreurs correctement
```

---

## 🎮 Phase 3: Lichess API Integration (Jour 5)

### Étapes de développement
1. **Service Lichess**
   - Client HTTP avec requests
   - Authentification Bearer token
   - Gestion rate limiting

2. **Endpoint import games**
   - POST /api/import-games
   - Validation username
   - Parsing PGN depuis Lichess
   - Stockage en DB

3. **Endpoint stats utilisateur**
   - GET /api/stats/{username}
   - Récupération rating
   - Historique parties

4. **Gestion erreurs API**
   - User not found
   - Rate limit exceeded
   - Network timeout

### Tests Phase 3
```bash
# Test 1: Connexion Lichess API (sans token)
curl "https://lichess.org/api/user/DrNykterstein"
# Succès: Données du joueur retournées

# Test 2: Import games avec token
curl -X POST http://localhost/api/import-games \
  -H "Content-Type: application/json" \
  -d '{"username": "YOUR_USERNAME", "count": 5}'
# Succès: 5 parties importées et stockées

# Test 3: Vérification DB
docker exec chess-coach-backend sqlite3 /data/chess_coach.db \
  "SELECT COUNT(*) FROM games;"
# Succès: Nombre de parties correct

# Test 4: Gestion username invalide
curl -X POST http://localhost/api/import-games \
  -d '{"username": "invalid_user_999", "count": 5}'
# Succès: Erreur 404 claire

# Test 5: Stats utilisateur
curl http://localhost/api/stats/DrNykterstein
# Succès: Rating et stats retournés

# Test 6: Rate limiting
# Envoyer 10 requêtes rapidement
# Succès: Gestion gracieuse du rate limit
```

---

## 🤖 Phase 4: AI Integration - OpenRouter (Jours 6-7)

### Étapes de développement
1. **Service OpenRouter**
   - Client HTTP pour OpenRouter API
   - Configuration Mistral-7B
   - Gestion des tokens

2. **Prompt engineering**
   - Template pour analyse d'erreurs
   - Contexte : position, évaluation, meilleur coup
   - Output structuré (insights + exercices)

3. **Pipeline analyse complète**
   - Stockfish → Erreurs techniques
   - OpenRouter → Interprétation humaine
   - Génération insights
   - Création 3-5 exercices

4. **Endpoint analyse complet**
   - POST /api/analyze/{game_id}
   - Orchestration Stockfish + AI
   - Stockage résultats
   - Cache pour éviter re-calcul

### Tests Phase 4
```bash
# Test 1: Connexion OpenRouter
curl https://openrouter.ai/api/v1/models \
  -H "Authorization: Bearer $OPENROUTER_KEY"
# Succès: Liste des modèles disponibles

# Test 2: Prompt simple
curl -X POST http://localhost/api/test-ai \
  -H "Content-Type: application/json" \
  -d '{"errors": [{"move": "Qh4", "eval_before": 0.5, "eval_after": -3.2}]}'
# Succès: Explication claire retournée

# Test 3: Analyse complète d'une partie
curl -X POST http://localhost/api/analyze \
  -d '{"game_id": "abc123"}'
# Succès: Retourne errors + insights + exercises

# Test 4: Qualité des insights
# Vérifier manuellement si les explications sont pertinentes
# Succès: Insights compréhensibles et utiles

# Test 5: Génération exercices
# Vérifier structure : FEN + solution + explication
# Succès: 3-5 exercices créés

# Test 6: Performance temps
# Mesurer temps total d'analyse
# Succès: < 30 secondes pour partie 40 coups

# Test 7: Coût API
# Analyser 10 parties et vérifier logs tokens
# Succès: Coût < $0.01 pour 10 analyses
```

---

## 🎨 Phase 5: Frontend Dashboard (Jours 8-10)

### Étapes de développement
1. **Setup React + Vite**
   - Configuration Tailwind CSS
   - Router basique
   - Services API (fetch wrapper)

2. **Composant Import Games**
   - Input username Lichess
   - Bouton import
   - Loading state
   - Liste parties importées

3. **Composant Game List**
   - Table parties avec détails
   - Filtre par résultat
   - Sélection partie

4. **Composant Analysis Display**
   - Échiquier interactif (react-chessboard)
   - Liste erreurs avec positions
   - Explications AI
   - Exercices proposés

5. **Dashboard Stats**
   - Chart évolution rating (Recharts)
   - Stats globales
   - Patterns récurrents

6. **UI/UX polish**
   - Design responsive
   - Loading skeletons
   - Messages erreur clairs
   - Dark mode (optionnel)

### Tests Phase 5
```bash
# Test 1: Build frontend
docker-compose build frontend
# Succès: Build sans erreur

# Test 2: Accès interface
# Ouvrir http://localhost/
# Succès: Dashboard s'affiche

# Test 3: Import games via UI
# 1. Entrer username "DrNykterstein"
# 2. Cliquer "Import"
# Succès: Parties apparaissent

# Test 4: Affichage partie
# Cliquer sur une partie
# Succès: PGN et détails affichés

# Test 5: Lancer analyse
# Bouton "Analyze" sur une partie
# Succès: Loading puis résultats

# Test 6: Navigation échiquier
# Cliquer sur une erreur
# Succès: Échiquier se positionne correctement

# Test 7: Responsive design
# Tester sur mobile (DevTools)
# Succès: Utilisable sur petit écran

# Test 8: Gestion erreurs UI
# Entrer username invalide
# Succès: Message d'erreur clair
```

---

## 🚀 Phase 6: Integration & Deployment (Jours 11-12)

### Étapes de développement
1. **Tests d'intégration end-to-end**
   - Workflow complet : Import → Analyse → Display
   - Gestion des erreurs bout-en-bout
   - Performance sous charge

2. **Configuration production**
   - Variables d'environnement
   - Logs structurés
   - Health checks avancés

3. **Documentation**
   - README.md avec quick start
   - Guide déploiement VPS
   - Troubleshooting commun

4. **Scripts utilitaires**
   - Backup DB
   - Clear cache
   - Monitoring logs

5. **Optimisations finales**
   - Compression Nginx
   - Cache headers
   - Minification assets

### Tests Phase 6
```bash
# Test E2E 1: Workflow complet nouveau user
# 1. Import 10 parties
# 2. Analyser 3 parties
# 3. Voir insights
# Succès: Tout fonctionne sans erreur

# Test E2E 2: Performance
ab -n 10 -c 2 http://localhost/api/health
# Succès: Toutes requêtes < 100ms

# Test E2E 3: Mémoire sous charge
# Lancer 5 analyses en parallèle
docker stats
# Succès: RAM totale < 2GB

# Test E2E 4: Persistance données
docker-compose down
docker-compose up -d
# Vérifier que les parties importées sont toujours là
# Succès: Données conservées

# Test E2E 5: Backup/Restore
./scripts/backup.sh
docker-compose down -v
./scripts/restore.sh
# Succès: Données restaurées

# Test E2E 6: Logs
docker-compose logs --tail=50 backend
# Succès: Logs clairs et structurés

# Test E2E 7: Crash recovery
docker kill chess-coach-backend
# Attendre restart automatique
# Succès: Service redémarre automatiquement

# Test E2E 8: Clean deploy
# Sur VPS vierge Ubuntu
git clone <repo>
cp .env.example .env
# Éditer .env avec tokens
docker-compose up -d
# Succès: App accessible en < 5 min
```

---

## ✅ Checklist finale MVP

### Fonctionnalités
- [ ] Import de 10+ parties depuis Lichess
- [ ] Détection précise blunders/mistakes/inaccuracies
- [ ] Génération insights AI pertinents
- [ ] Dashboard avec liste parties et stats
- [ ] Au moins 3 exercices par analyse
- [ ] Temps analyse < 30s par partie

### Performance
- [ ] Consommation RAM < 1.8GB total
- [ ] API répond en < 3s
- [ ] Frontend charge en < 3s
- [ ] Supporte 10 utilisateurs simultanés
- [ ] Cache fonctionne (pas de re-analyse)

### Robustesse
- [ ] Gère Lichess API down gracieusement
- [ ] Gère OpenRouter timeout
- [ ] Messages erreur clairs utilisateur
- [ ] Logs permettent debug
- [ ] Redémarre après crash

### Déploiement
- [ ] Build Docker sans erreur
- [ ] Volumes persistent les données
- [ ] .env configuré correctement
- [ ] Documentation README complète
- [ ] Scripts backup fonctionnels

### Sécurité basique
- [ ] Tokens en variables d'environnement
- [ ] Pas de secrets dans le code
- [ ] CORS configuré correctement
- [ ] Nginx limite taille requêtes

---

## 📊 Tests de validation finale

```bash
# Scénario utilisateur réel
1. Déployer sur VPS vierge
2. Configurer avec vraies clés API
3. Importer parties d'un vrai compte Lichess
4. Analyser 5 parties différentes
5. Vérifier que les insights sont utiles
6. Tester sur mobile
7. Redémarrer serveur et vérifier persistance
8. Surveiller coûts OpenRouter sur 1 semaine

# Critères de succès MVP
✅ Un utilisateur peut obtenir des insights utiles
✅ L'analyse est plus rapide que faire manuellement
✅ Les recommandations aident vraiment à progresser
✅ Le système est stable sur 1 semaine
✅ Coût < $1 pour 100 analyses
```

---

## 📝 Notes importantes

- **Chaque phase doit être testée avant de passer à la suivante**
- **Les tests sont aussi importants que le code**
- **Prioriser la simplicité et la robustesse sur la perfection**
- **Documenter les décisions techniques au fur et à mesure**
- **Garder un œil sur la consommation mémoire à chaque étape**

---

**Date de création**: 2025-10-26
**Référence**: Voir [Claude.md](./Claude.md) pour les spécifications complètes du projet
