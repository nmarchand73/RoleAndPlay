# 🎲 RoleAndPlay - Maître de Jeu IA

**Un système complet de jeu de rôle avec Maître de Jeu IA pour l'univers de Pangée**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-green.svg)](https://openai.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🌟 Fonctionnalités

### 🎭 Maître de Jeu IA
- **Narration immersive** avec descriptions sensorielles riches
- **Gestion des PNJ** avec personnalités distinctes et relations
- **Système de dés** automatisé avec jets critiques
- **Adaptation narrative** aux choix des joueurs

### 🏰 Univers de Pangée
- **5 races jouables** : Humain, Elfe, Nain, Orc, Halfelin
- **5 classes** : Guerrier, Mage, Voleur, Clerc, Rôdeur
- **Système de magie** complet avec sorts et emplacements
- **Monstres et créatures** avec statistiques détaillées
- **Lieux et factions** pour des aventures riches

### 🎮 Interface Ergonomique
- **Interface Streamlit** intuitive et responsive
- **Création de personnage** guidée avec calculs automatiques
- **Actions rapides** intégrées dans l'histoire
- **Système d'équipement** complet
- **Grimoire de sorts** pour classes magiques

### 💾 Persistance
- **Sauvegarde automatique** des sessions
- **Historique complet** des parties
- **Gestion des personnages** et relations
- **Base de données SQLite** intégrée

## 🚀 Installation

### Prérequis
- Python 3.8+
- Clé API OpenAI ou Anthropic

### Installation
```bash
# Cloner le repository
git clone https://github.com/nmarchand73/RoleAndPlay.git
cd RoleAndPlay

# Installer les dépendances
pip install -r requirements.txt

# Configurer les clés API
cp config.yaml config_local.yaml
# Éditer config_local.yaml avec vos clés API
```

### Configuration
Éditez `config.yaml` ou `config_local.yaml` :
```yaml
api_keys:
  openai: YOUR_OPENAI_API_KEY
  anthropic: YOUR_ANTHROPIC_API_KEY

llm:
  provider: openai
  model: gpt-4o-mini
  max_tokens: 2000
  temperature: 0.8
```

## 🎯 Utilisation

### Lancer l'application
```bash
streamlit run ui/streamlit_simple.py
```

L'interface sera accessible sur `http://localhost:8501`

### Créer une session
1. **Commencer l'aventure** : Cliquez sur "🚀 COMMENCER L'AVENTURE"
2. **Créer un personnage** : Choisissez race, classe et attributs
3. **Commencer à jouer** : Dialoguez avec le MJ IA

### Actions disponibles
- **💬 Dialogue libre** : Écrivez vos actions dans la zone de texte
- **🎯 Actions rapides** : Attaquer, Se défendre, Explorer, Parler
- **🔮 Sorts** : Pour les classes magiques (Mage, Clerc, Rôdeur)
- **👹 Rencontres** : Demander une rencontre au MJ
- **🎲 Dés** : Lancer des dés avec le système intégré

## 🏗️ Architecture

### Structure du projet
```
RoleAndPlay/
├── src/                    # Code source principal
│   ├── core/              # Cœur du système (MJ, LLM, prompts)
│   ├── mechanics/         # Mécaniques de jeu (dés, personnages)
│   ├── knowledge/         # Base de connaissances (règles, lore)
│   └── storage/           # Persistance (base de données)
├── data/                  # Données du jeu
│   ├── rules/            # Règles unifiées (YAML)
│   ├── lore/             # Lore et univers
│   └── sessions/         # Sessions sauvegardées
├── ui/                    # Interface utilisateur
│   └── streamlit_simple.py
├── tests/                 # Tests unitaires
└── books/                 # Documentation source (PDFs)
```

### Composants principaux

#### 🧠 GameMaster (`src/core/game_master.py`)
- Orchestrateur principal du jeu
- Gestion du flux narratif
- Intégration avec le LLM

#### 📚 RulesEngine (`src/knowledge/rules_engine.py`)
- Chargement des règles unifiées
- Calculs automatiques (PV, CA, modificateurs)
- Accès aux données de jeu

#### 🎲 DiceSystem (`src/mechanics/dice_system.py`)
- Système de dés complet
- Jets critiques et échecs
- Statistiques de jeu

#### 💾 SessionManager (`src/storage/session_manager.py`)
- Gestion des sessions
- Sauvegarde automatique
- Historique des parties

## 📊 Données du Jeu

### Règles Unifiées (`data/rules/game_rules.yaml`)
- **Races** : 5 races avec traits et bonus
- **Classes** : 5 classes avec progression
- **Compétences** : 17 compétences complètes
- **Équipement** : 16 objets (armes, armures, outils)
- **Sorts** : Système de magie complet
- **Monstres** : Créatures et adversaires
- **Lieux** : Géographie de Pangée
- **Quêtes** : Scénarios d'aventure

### Système de Résolution
- **Dé principal** : d20
- **Classes de difficulté** : 10 (facile) à 30 (légendaire)
- **Jets critiques** : 1 (échec) et 20 (succès)
- **Modificateurs** : (attribut - 10) / 2

## 🧪 Tests

```bash
# Lancer tous les tests
python -m pytest tests/

# Tests spécifiques
python tests/run_tests.py
```

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 🙏 Remerciements

- **Rôle'N Play** pour l'inspiration et l'univers de Pangée
- **OpenAI** pour l'API GPT-4
- **Streamlit** pour l'interface utilisateur
- **La communauté JDR** pour les retours et suggestions

## 👨‍💻 Auteur

**nmarchand73** - Développeur et passionné de jeux de rôle

- GitHub: [@nmarchand73](https://github.com/nmarchand73)
- Projet: [RoleAndPlay](https://github.com/nmarchand73/RoleAndPlay)

## 📞 Support

Pour toute question ou suggestion :
- Ouvrir une [Issue](https://github.com/nmarchand73/RoleAndPlay/issues)
- Contacter via [GitHub Discussions](https://github.com/nmarchand73/RoleAndPlay/discussions)

---

**🎲 Prêt pour l'aventure ? Lancez RoleAndPlay et explorez l'univers de Pangée !**