#!/usr/bin/env python3
"""
Interface Streamlit simplifiée pour l'Agent Maître de Jeu
Interface ergonomique et intuitive pour jouer
"""

import streamlit as st
import sys
import os
from datetime import datetime
from typing import Dict, List, Any, Optional

# Ajouter le répertoire src au path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, '..', 'src')
sys.path.insert(0, src_dir)

from core.game_master import game_master, GameMasterResponse
from storage.session_manager import session_manager
from mechanics.character_manager import Race, CharacterClass, Attribute
from mechanics.dice_system import dice_system
from knowledge.rules_engine import rules_engine


def extract_clickable_options(content):
    """Extrait les options cliquables d'un message du MJ"""
    import re
    
    options = []
    
    # Pattern principal pour le format standardisé
    # Cherche "**Que souhaitez-vous faire ?**" suivi d'options avec tirets
    main_pattern = r'\*\*Que souhaitez-vous faire\?\*\*\s*\n((?:- .+\n?)+)'
    main_match = re.search(main_pattern, content, re.MULTILINE | re.DOTALL)
    
    if main_match:
        # Extraire toutes les options avec tirets
        options_text = main_match.group(1)
        option_lines = options_text.strip().split('\n')
        
        for line in option_lines:
            line = line.strip()
            if line.startswith('- '):
                option = line[2:].strip()  # Enlever le tiret et l'espace
                if option and len(option) > 3:
                    options.append(option)
    
    # Si pas d'options trouvées, chercher toutes les lignes avec tirets
    if not options:
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('- ') and len(line) > 3:
                option = line[2:].strip()  # Enlever le tiret et l'espace
                if option and len(option) > 3:
                    options.append(option)
    
    # Patterns de fallback pour d'autres formats
    if not options:
        patterns = [
            r'^\s*[-•]\s*(.+?)(?:\n|$)',  # Liste avec tirets ou puces
            r'^\s*\d+\.\s*(.+?)(?:\n|$)',  # Liste numérotée
            r'^\s*[a-zA-Z]\.\s*(.+?)(?:\n|$)',  # Liste alphabétique
        ]
        
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            for pattern in patterns:
                match = re.match(pattern, line)
                if match:
                    option = match.group(1).strip()
                    if option and len(option) > 3:
                        options.append(option)
                        break
    
      # Debug supprimé pour une interface plus propre
    
    return options[:6]  # Limiter à 6 options maximum


def init_session_state():
    """Initialise l'état de la session Streamlit"""
    if 'session_id' not in st.session_state:
        st.session_state.session_id = None
    if 'character_creation_mode' not in st.session_state:
        st.session_state.character_creation_mode = False
    if 'selected_character' not in st.session_state:
        st.session_state.selected_character = None


def display_welcome_screen():
    """Écran d'accueil simplifié"""
    st.markdown("""
    <div style="text-align: center; padding: 3rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                border-radius: 1rem; margin: 2rem 0; color: white;">
        <h1 style="color: white; margin-bottom: 1rem; font-size: 3rem;">🎲 Maître de Jeu IA</h1>
        <h2 style="color: white; margin-bottom: 2rem;">Univers de Pangée</h2>
        <p style="font-size: 1.3rem; margin-bottom: 3rem;">
            Votre aventure épique vous attend dans un monde médiéval-fantastique !
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Bouton principal pour commencer
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 COMMENCER L'AVENTURE", use_container_width=True, type="primary", key="start_adventure_btn"):
            # Créer une session automatiquement
            try:
                session_id = session_manager.create_session("Aventure Épique")
                st.session_state.session_id = session_id
                st.success("🎉 Session créée ! Votre aventure commence !")
                st.rerun()
            except Exception as e:
                st.error(f"Erreur: {e}")
    
    # Informations rapides
    st.markdown("### 🌟 Fonctionnalités")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **🎭 Narration Immersive**
        - Descriptions sensorielles
        - PNJ avec personnalités
        - Monde vivant et réactif
        """)
    
    with col2:
        st.markdown("""
        **🎲 Système de Jeu**
        - Dés automatisés
        - Création de personnages
        - Gestion d'inventaire
        """)
    
    with col3:
        st.markdown("""
        **💾 Persistance**
        - Sauvegarde automatique
        - Sessions multiples
        - Historique complet
        """)


def display_active_character():
    """Affiche le personnage actif avec toutes les informations"""
    if st.session_state.selected_character:
        char = st.session_state.selected_character
        st.markdown("### 👤 Personnage Actif")
        
        # Informations principales
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"**{char['name']}**")
            st.markdown(f"*{char['race']} {char['class']} - Niveau {char['level']}*")
            if char.get('description'):
                st.markdown(f"*{char['description']}*")
        
        with col2:
            # Points de vie avec barre de progression
            hp_percentage = char['hp_current'] / char['hp_max'] if char['hp_max'] > 0 else 0
            st.progress(hp_percentage, text=f"PV: {char['hp_current']}/{char['hp_max']}")
            
            # Modificateurs calculés
            for attr, value in char['attributes'].items():
                modifier = (value - 10) // 2
                st.markdown(f"**{attr}:** {value} ({modifier:+d})")
        
        with col3:
            # Inventaire
            if char.get('inventory'):
                st.markdown("**Inventaire:**")
                for item in char['inventory'][:5]:  # Limiter l'affichage
                    st.markdown(f"• {item}")
                if len(char['inventory']) > 5:
                    st.markdown(f"... et {len(char['inventory']) - 5} autres objets")
            
            # Relations
            if char.get('relationships'):
                st.markdown("**Relations:**")
                for npc, relation in char['relationships'].items():
                    st.markdown(f"• {npc}: {relation}")
        
        # Panneau d'équipement détaillé
        st.markdown("---")
        display_equipment_panel(char)
    
    else:
        st.info("👤 Aucun personnage actif")
        if st.button("➕ Créer un personnage", key="create_character_side_btn"):
            st.session_state.character_creation_mode = True
            st.rerun()


def display_equipment_panel(character):
    """Affiche le panneau d'équipement détaillé"""
    st.markdown("### ⚔️ Équipement")
    
    # Obtenir l'équipement depuis les règles
    equipment_data = rules_engine.rules_data.get('equipment', {})
    
    # Catégories d'équipement
    categories = {
        'weapons': '🗡️ Armes',
        'armor': '🛡️ Armures', 
        'shields': '🛡️ Boucliers',
        'tools': '🔧 Outils',
        'consumables': '🧪 Consommables'
    }
    
    for category_key, category_name in categories.items():
        if category_key in equipment_data:
            st.markdown(f"**{category_name}**")
            
            # Afficher les objets de cette catégorie
            items = equipment_data[category_key]
            for item_key, item_data in items.items():
                if isinstance(item_data, dict) and 'name' in item_data:
                    # Créer un bouton pour chaque objet
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        item_name = item_data.get('name', item_key)
                        item_desc = item_data.get('description', '')
                        st.write(f"**{item_name}**")
                        if item_desc:
                            st.caption(item_desc)
                    
                    with col2:
                        # Afficher les stats de l'objet
                        if 'damage' in item_data:
                            st.write(f"💥 {item_data['damage']}")
                        if 'ac_bonus' in item_data:
                            st.write(f"🛡️ +{item_data['ac_bonus']}")
                        if 'weight' in item_data:
                            st.write(f"⚖️ {item_data['weight']}kg")
                    
                    with col3:
                        # Bouton pour équiper/ajouter à l'inventaire
                        if st.button(f"➕", key=f"equip_{item_key}", help="Ajouter à l'inventaire"):
                            # Ajouter l'objet à l'inventaire du personnage
                            if 'inventory' not in character:
                                character['inventory'] = []
                            character['inventory'].append(item_name)
                            st.success(f"{item_name} ajouté à l'inventaire !")
                            st.rerun()
            
            st.markdown("---")
    
    # Inventaire actuel du personnage
    if character.get('inventory'):
        st.markdown("**🎒 Inventaire Actuel:**")
        for i, item in enumerate(character['inventory']):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"• {item}")
            with col2:
                if st.button("❌", key=f"remove_{i}", help="Retirer de l'inventaire"):
                    character['inventory'].pop(i)
                    st.success(f"{item} retiré de l'inventaire !")
                    st.rerun()


# Fonctions supprimées - maintenant intégrées dans l'histoire via le MJ


def display_game_interface():
    """Interface de jeu simplifiée"""
    # Header avec session active
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"### 🎮 Session Active: {st.session_state.session_id[:8]}...")
    
    with col2:
        if st.button("🔄 Actualiser", use_container_width=True, key="refresh_btn"):
            st.rerun()
    
    with col3:
        if st.button("❌ Quitter", use_container_width=True, key="quit_btn"):
            st.session_state.session_id = None
            st.rerun()
    
    # Affichage du personnage actif
    if st.session_state.selected_character:
        display_active_character()
    else:
        # Pas de personnage - afficher un appel à l'action
        st.markdown("### 👤 Création de Personnage Requise")
        st.info("🎭 Vous devez créer un personnage pour commencer votre aventure !")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🎲 Créer Mon Personnage", use_container_width=True, type="primary", key="create_character_main_btn"):
                st.session_state.character_creation_mode = True
                st.rerun()
        
        # Modal de création de personnage directement ici
        if st.session_state.character_creation_mode:
            character_creation_modal()
        
        st.markdown("---")
    
    # Zone de chat principale
    st.markdown("### 💬 Dialogue avec le MJ")
    
    # Afficher l'historique
    try:
        messages = session_manager.get_session_history(st.session_state.session_id, limit=10)
        
        if messages:
            for message in messages:
                if message.role == "user":
                    with st.chat_message("user"):
                        st.markdown(message.content)
                elif message.role == "assistant":
                    with st.chat_message("assistant"):
                        # Nettoyer le contenu pour éviter les problèmes de markdown
                        clean_content = message.content
                        # Remplacer les caractères qui causent des problèmes de formatage
                        clean_content = clean_content.replace('~~', '')  # Enlever le texte barré
                        # Enlever les points de suspension à la fin
                        clean_content = clean_content.rstrip('.')
                        st.markdown(clean_content)
                        
                        # Détecter et rendre les options cliquables
                        content = message.content
                        # Détection plus large pour tous les messages du MJ
                        has_options = any(phrase in content for phrase in [
                            "**Que souhaitez-vous faire ?**",
                            "**Que faites-vous ?**",
                            "**Que voulez-vous faire ?**",
                            "**Que décidez-vous ?**",
                            "**Que choisissez-vous ?**",
                            "**Options :**",
                            "**Choix :**",
                            "**Actions :**"
                        ]) or any(line.strip().startswith('- ') for line in content.split('\n'))
                        
                        # Si le message se termine par "..." ou semble incomplet, considérer qu'il manque des options
                        if not has_options and (content.strip().endswith('...') or len(content.strip()) < 100):
                            has_options = True  # Forcer l'ajout d'options par défaut
                        
                        # Debug: afficher le contenu pour diagnostiquer (seulement en mode debug)
                        if not has_options:
                            # Debug discret - seulement si nécessaire
                            with st.expander("🔍 Debug: Message sans options", expanded=False):
                                st.write(f"Contenu: {content[:200]}...")
                            
                            # Si le message se termine par "..." ou semble incomplet, ajouter des options par défaut
                            if content.strip().endswith('...') or len(content.strip()) < 100:
                                st.write("⚠️ Message incomplet ou sans options - Ajout d'options par défaut")
                                
                                # Options contextuelles basées sur le contenu
                                if "arène" in content.lower() or "combat" in content.lower():
                                    default_options = [
                                        "Entrer dans l'arène",
                                        "Observer les combats",
                                        "Parler aux spectateurs",
                                        "Chercher des informations"
                                    ]
                                elif "taverne" in content.lower() or "tavernier" in content.lower():
                                    default_options = [
                                        "S'asseoir à une table",
                                        "Parler au tavernier",
                                        "Écouter les conversations",
                                        "Commander à boire"
                                    ]
                                elif "forêt" in content.lower() or "nature" in content.lower():
                                    default_options = [
                                        "Explorer la forêt",
                                        "Chercher des traces",
                                        "Écouter les bruits",
                                        "Suivre un sentier"
                                    ]
                                else:
                                    default_options = [
                                        "Continuer l'exploration",
                                        "Examiner les environs",
                                        "Poser une question",
                                        "Autre action"
                                    ]
                                st.markdown("**Actions rapides :**")
                                cols = st.columns(min(len(default_options), 3))
                                for i, option in enumerate(default_options):
                                    with cols[i % 3]:
                                        if st.button(f"🎯 {option}", use_container_width=True, key=f"default_action_{i}_{hash(option)}"):
                                            try:
                                                with st.spinner("🎭 Le MJ traite votre choix..."):
                                                    game_master.load_session(st.session_state.session_id)
                                                    response = game_master.process_player_input(option)
                                                    if response:
                                                        st.success("🎉 Action traitée !")
                                                        st.rerun()
                                            except Exception as e:
                                                st.error(f"Erreur: {e}")
                        
                        if has_options:
                            # Extraire les options du message
                            options = extract_clickable_options(content)
                            if options:
                                st.markdown("**Actions rapides :**")
                                cols = st.columns(min(len(options), 3))
                                for i, option in enumerate(options):
                                    with cols[i % 3]:
                                        if st.button(f"🎯 {option}", use_container_width=True, key=f"quick_action_{i}_{hash(option)}"):
                                            # Envoyer l'option comme message utilisateur
                                            try:
                                                with st.spinner("🎭 Le MJ traite votre choix..."):
                                                    game_master.load_session(st.session_state.session_id)
                                                    response = game_master.process_player_input(option)
                                                    if response:
                                                        st.success("🎉 Action traitée !")
                                                        st.rerun()
                                            except Exception as e:
                                                st.error(f"Erreur: {e}")
                            else:
                                # Debug: afficher le contenu si aucune option n'est trouvée
                                st.write("🔍 Aucune option détectée dans ce message")
                                
                elif message.role == "system":
                    with st.chat_message("system"):
                        st.markdown(f"⚙️ **Système:** {message.content}")
        else:
            st.info("🎲 Votre session est prête ! Commencez à dialoguer avec le MJ.")
    except Exception as e:
        st.error(f"Erreur: {e}")
    
    # Input du joueur
    st.markdown("### ✍️ Votre Action")
    user_input = st.text_area("Que faites-vous ?", height=100, key="player_input_text", 
                             placeholder="Décrivez votre action, dialogue, ou question...")
    
    # Actions rapides intégrées dans l'histoire
    if st.session_state.selected_character:
        char = st.session_state.selected_character
        st.markdown("**🎯 Actions Rapides:**")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("🗡️ Attaquer", use_container_width=True, key="quick_attack_btn"):
                if st.session_state.session_id:
                    try:
                        with st.spinner("🎭 Le MJ gère votre attaque..."):
                            attack_request = "J'attaque avec mon arme !"
                            game_master.load_session(st.session_state.session_id)
                            response = game_master.process_player_input(attack_request)
                            if response:
                                st.success("⚔️ Attaque gérée !")
                                st.rerun()
                    except Exception as e:
                        st.error(f"Erreur: {e}")
        
        with col2:
            if st.button("🛡️ Se défendre", use_container_width=True, key="quick_defend_btn"):
                if st.session_state.session_id:
                    try:
                        with st.spinner("🎭 Le MJ gère votre défense..."):
                            defend_request = "Je me mets en position défensive !"
                            game_master.load_session(st.session_state.session_id)
                            response = game_master.process_player_input(defend_request)
                            if response:
                                st.success("🛡️ Défense gérée !")
                                st.rerun()
                    except Exception as e:
                        st.error(f"Erreur: {e}")
        
        with col3:
            if st.button("🔍 Explorer", use_container_width=True, key="quick_explore_btn"):
                if st.session_state.session_id:
                    try:
                        with st.spinner("🎭 Le MJ décrit l'environnement..."):
                            explore_request = "J'examine attentivement les environs."
                            game_master.load_session(st.session_state.session_id)
                            response = game_master.process_player_input(explore_request)
                            if response:
                                st.success("🔍 Exploration gérée !")
                                st.rerun()
                    except Exception as e:
                        st.error(f"Erreur: {e}")
        
        with col4:
            if st.button("💬 Parler", use_container_width=True, key="quick_talk_btn"):
                if st.session_state.session_id:
                    try:
                        with st.spinner("🎭 Le MJ gère votre dialogue..."):
                            talk_request = "Je m'adresse aux personnes présentes."
                            game_master.load_session(st.session_state.session_id)
                            response = game_master.process_player_input(talk_request)
                            if response:
                                st.success("💬 Dialogue géré !")
                                st.rerun()
                    except Exception as e:
                        st.error(f"Erreur: {e}")
        
        st.markdown("---")
    
    # Boutons d'action
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📤 Envoyer", use_container_width=True, type="primary", key="send_message_btn"):
            if user_input:
                try:
                    # Utiliser le GameMaster pour traiter l'input du joueur
                    with st.spinner("🎭 Le MJ réfléchit..."):
                        # Charger la session dans le GameMaster
                        game_master.load_session(st.session_state.session_id)
                        
                        # Traiter l'input avec toute la logique du GameMaster
                        response = game_master.process_player_input(user_input)
                        
                        # Afficher la réponse
                        if response:
                            st.success("🎉 Réponse du MJ générée !")
                            st.rerun()
                        else:
                            st.error("Erreur lors du traitement de votre message")
                except Exception as e:
                    st.error(f"Erreur: {e}")
            else:
                st.warning("Veuillez écrire quelque chose !")
    
    with col2:
        if st.button("🎲 Lancer 1d20", use_container_width=True, key="roll_d20_btn"):
            try:
                # Utiliser le système de dés complet
                result = dice_system.roll_dice("1d20")
                
                # Afficher le résultat avec style
                if result.is_critical_success:
                    st.success(f"🎉 **Succès Critique !** Résultat: {result.total}")
                elif result.is_critical_failure:
                    st.error(f"💥 **Échec Critique !** Résultat: {result.total}")
                else:
                    st.info(f"🎲 Résultat: {result.total}")
                
                # Ajouter à l'historique si une session est active
                if st.session_state.session_id:
                    dice_message = f"Lance de dé: 1d20 = {result.total}"
                    if result.is_critical_success:
                        dice_message += " (Succès Critique!)"
                    elif result.is_critical_failure:
                        dice_message += " (Échec Critique!)"
                    
                    session_manager.add_message(
                        st.session_state.session_id,
                        "system",
                        dice_message,
                        {"type": "dice_roll", "formula": "1d20", "result": result.total}
                    )
                    
            except Exception as e:
                st.error(f"Erreur: {e}")
    
    # Bouton pour lancer un sort (intégré dans l'histoire)
    if st.session_state.selected_character:
        char = st.session_state.selected_character
        if char.get('class') in ['mage', 'cleric', 'ranger']:  # Classes avec magie
            if st.button("🔮 Lancer Sort", use_container_width=True, key="spells_btn"):
                if st.session_state.session_id:
                    try:
                        with st.spinner("🎭 Le MJ traite votre sort..."):
                            # Demander au MJ de gérer le sort
                            spell_request = "Je souhaite lancer un sort. Que puis-je faire avec ma magie ?"
                            
                            # Utiliser le GameMaster pour gérer le sort narrativement
                            game_master.load_session(st.session_state.session_id)
                            response = game_master.process_player_input(spell_request)
                            
                            if response:
                                st.success("🎉 Sort géré par le MJ !")
                                st.rerun()
                    except Exception as e:
                        st.error(f"Erreur: {e}")
                else:
                    st.warning("Aucune session active")
    
    # Bouton pour demander une rencontre au MJ
    if st.button("👹 Demander Rencontre", use_container_width=True, key="encounter_btn"):
        if st.session_state.session_id:
            try:
                with st.spinner("🎭 Le MJ prépare une rencontre..."):
                    # Demander au MJ de générer une rencontre
                    encounter_request = "Je souhaite rencontrer un adversaire ou une créature intéressante. Que se passe-t-il ?"
                    
                    # Utiliser le GameMaster pour générer une rencontre narrative
                    game_master.load_session(st.session_state.session_id)
                    response = game_master.process_player_input(encounter_request)
                    
                    if response:
                        st.success("🎉 Rencontre générée par le MJ !")
                        st.rerun()
            except Exception as e:
                st.error(f"Erreur: {e}")
        else:
            st.warning("Aucune session active")
    
    with col3:
        if st.button("📊 Statistiques", use_container_width=True, key="stats_btn_2"):
            try:
                # Afficher les statistiques complètes
                stats = dice_system.get_statistics()
                
                st.markdown("### 📊 Statistiques de Jeu")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**🎲 Dés Lancés:**")
                    st.write(f"Total: {stats.get('total_rolls', 0)}")
                    st.write(f"Succès critiques: {stats.get('critical_successes', 0)}")
                    st.write(f"Échecs critiques: {stats.get('critical_failures', 0)}")
                
                with col2:
                    st.markdown("**📈 Moyennes:**")
                    st.write(f"D20: {stats.get('avg_d20', 0):.1f}")
                    st.write(f"D6: {stats.get('avg_d6', 0):.1f}")
                    st.write(f"Total: {stats.get('avg_total', 0):.1f}")
                
            except Exception as e:
                st.error(f"Erreur: {e}")
    
    with col4:
        if st.button("📚 Règles", use_container_width=True, key="rules_btn"):
            try:
                # Afficher les informations des règles
                st.markdown("### 📚 Système de Règles")
                
                # Races disponibles
                races = rules_engine.rules_data.get('races', {})
                st.markdown("**🏰 Races disponibles:**")
                for race_name, race_data in races.items():
                    st.write(f"• **{race_data['name']}**: {race_data['description']}")
                
                # Classes disponibles
                classes = rules_engine.rules_data.get('classes', {})
                st.markdown("**⚔️ Classes disponibles:**")
                for class_name, class_data in classes.items():
                    st.write(f"• **{class_data['name']}**: {class_data['hit_die']} dé de vie")
                
                # Compétences
                skills = rules_engine.get_all_skills()
                st.markdown(f"**🎯 Compétences:** {len(skills)} disponibles")
                
                # Équipement
                equipment = rules_engine.rules_data.get('equipment', {})
                total_items = sum(len(cat) for cat in equipment.values()) if equipment else 0
                st.markdown(f"**⚔️ Équipement:** {total_items} objets")
                
                # Monstres disponibles
                monsters = rules_engine.rules_data.get('monsters', {})
                st.markdown(f"**👹 Monstres:** {len(monsters)} créatures")
                
                # Lieux disponibles
                locations = rules_engine.rules_data.get('locations', {})
                st.markdown(f"**🗺️ Lieux:** {len(locations)} endroits")
                
                # Quêtes disponibles
                quests = rules_engine.rules_data.get('quests', {})
                st.markdown(f"**📜 Quêtes:** {len(quests)} scénarios")
                
            except Exception as e:
                st.error(f"Erreur: {e}")
    
    with col4:
        if st.button("🎲 Lancer 1d20", use_container_width=True, key="roll_d20_btn_2"):
            try:
                # Afficher les statistiques complètes
                stats = dice_system.get_statistics()
                
                st.markdown("### 📊 Statistiques de Jeu")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**🎲 Dés Lancés:**")
                    st.write(f"Total: {stats.get('total_rolls', 0)}")
                    st.write(f"Succès critiques: {stats.get('critical_successes', 0)}")
                    st.write(f"Échecs critiques: {stats.get('critical_failures', 0)}")
                
                with col2:
                    st.markdown("**📈 Moyennes:**")
                    st.write(f"D20: {stats.get('avg_d20', 0):.1f}")
                    st.write(f"D6: {stats.get('avg_d6', 0):.1f}")
                    st.write(f"Total: {stats.get('avg_total', 0):.1f}")
                
            except Exception as e:
                st.error(f"Erreur: {e}")


def character_creation_modal():
    """Modal de création de personnage simplifié"""
    if st.session_state.character_creation_mode:
        st.markdown("---")
        st.markdown("### 👤 Création de Personnage")
        
        # Description par défaut basée sur la race et la classe
        default_descriptions = {
            ("Humain", "Guerrier"): "Un humain robuste aux épaules larges, portant une épée rouillée et des cicatrices de combat. Ses yeux trahissent une détermination sans faille.",
            ("Humain", "Clerc"): "Un humain pieux aux traits sereins, vêtu de robes simples. Ses mains calleuses témoignent de son dévouement à sa foi.",
            ("Humain", "Rôdeur"): "Un humain agile aux mouvements félins, portant un arc et des vêtements de cuir. Ses yeux perçants scrutent l'horizon.",
            ("Elfe", "Guerrier"): "Un elfe gracieux mais redoutable, maniant une épée avec une précision mortelle. Ses oreilles pointues et ses yeux perçants trahissent sa nature elfique.",
            ("Elfe", "Clerc"): "Un elfe mystique aux traits angéliques, vêtu de robes élégantes. Sa sagesse millénaire se lit dans ses yeux anciens.",
            ("Elfe", "Rôdeur"): "Un elfe sylvain aux mouvements de chat, portant un arc long et des vêtements de feuilles. Il semble faire corps avec la nature.",
            ("Nain", "Guerrier"): "Un nain trapu et musclé, brandissant une hache de guerre. Sa barbe tressée et ses yeux pétillants cachent une force redoutable.",
            ("Nain", "Clerc"): "Un nain vénérable aux cheveux gris, portant un marteau sacré. Sa barbe blanche témoigne de sa sagesse ancestrale.",
            ("Nain", "Rôdeur"): "Un nain des montagnes aux jambes courtes mais agiles, portant une arbalète. Ses yeux perçants repèrent chaque détail.",
            ("Orc", "Guerrier"): "Un orc imposant aux muscles saillants, brandissant une épée massive. Ses crocs acérés et ses yeux rouges inspirent la crainte.",
            ("Orc", "Clerc"): "Un orc mystique aux traits plus doux, portant des symboles sacrés. Sa force physique cache une sagesse spirituelle.",
            ("Orc", "Rôdeur"): "Un orc agile aux mouvements de prédateur, portant un arc recourbé. Ses instincts de chasseur sont aiguisés."
        }
        
        # Informations de base - HORS du formulaire pour mise à jour en temps réel
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Nom du personnage", value="Nicolas", placeholder="Ex: Aelar, Thorin, Zara...", key="char_name")
            # Utiliser les races du moteur de règles
            available_races = list(rules_engine.rules_data.get('races', {}).keys())
            if not available_races:
                available_races = ["human", "elf", "dwarf", "orc", "halfling"]  # Fallback
            race = st.selectbox("Race", available_races, key="race_select")
        
        with col2:
            # Utiliser les classes du moteur de règles
            available_classes = list(rules_engine.rules_data.get('classes', {}).keys())
            if not available_classes:
                available_classes = ["warrior", "mage", "rogue", "cleric", "ranger"]  # Fallback
            char_class = st.selectbox("Classe", available_classes, key="class_select")
        
        # Description par défaut qui se met à jour automatiquement
        if race and char_class:
            default_desc = default_descriptions.get((race, char_class), f"Un {race.lower()} {char_class.lower()} prêt pour l'aventure.")
        else:
            default_desc = "Un aventurier prêt pour l'aventure."
        
        # Nettoyer la description pour éviter les problèmes de markdown
        clean_desc = default_desc.replace('~~', '').replace('**', '').replace('*', '')
        
        # Afficher la description de manière compacte
        st.markdown("---")
        
        # Description compacte en une ligne
        col_desc1, col_desc2 = st.columns([1, 3])
        with col_desc1:
            st.markdown(f"**{race} {char_class}**")
        with col_desc2:
            st.markdown(f"*{clean_desc}*")
        
        st.markdown("---")
        
        # Zone de texte compacte pour la description personnalisée
        description = st.text_area("Description personnalisée", value=default_desc, placeholder="Apparence et personnalité...", key="description_text", height=80)
        
        # Formulaire pour les attributs et validation
        with st.form("character_creation"):
            
            # Attributs simplifiés
            st.markdown("**Attributs (8-18, 10 = normal)**")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                strength = st.slider("Force", 8, 18, 10)
                dexterity = st.slider("Dextérité", 8, 18, 10)
            
            with col2:
                constitution = st.slider("Constitution", 8, 18, 10)
                intelligence = st.slider("Intelligence", 8, 18, 10)
            
            with col3:
                wisdom = st.slider("Sagesse", 8, 18, 10)
                charisma = st.slider("Charisme", 8, 18, 10)
            
            # Aperçu
            con_mod = (constitution - 10) // 2
            
            # Utiliser les règles pour calculer les PV
            class_data = rules_engine.get_character_class(char_class)
            if class_data:
                hit_die = class_data.hit_die
                hp_max = rules_engine.calculate_hit_points(1, hit_die, con_mod)
            else:
                # Fallback
                if char_class == "warrior":
                    hp_max = 8 + con_mod
                elif char_class == "cleric":
                    hp_max = 6 + con_mod
                else:
                    hp_max = 4 + con_mod
            
            st.info(f"**{name}** - {race} {char_class} | PV: {hp_max} | Niveau 1")
            
            # Boutons
            col1, col2 = st.columns(2)
            
            with col1:
                if st.form_submit_button("🎲 Créer le personnage", use_container_width=True, type="primary"):
                    if name and race and char_class:
                        # Créer le personnage
                        character_data = {
                            "name": name,
                            "race": race,
                            "class": char_class,
                            "description": description,
                            "level": 1,
                            "attributes": {
                                "Force": strength,
                                "Dextérité": dexterity,
                                "Constitution": constitution,
                                "Intelligence": intelligence,
                                "Sagesse": wisdom,
                                "Charisme": charisma
                            },
                            "hp_current": hp_max,
                            "hp_max": hp_max,
                              "inventory": rules_engine.get_character_class(char_class).starting_equipment if rules_engine.get_character_class(char_class) else ["Épée rouillée", "Bourse vide", "Rations de voyage"],
                            "equipment": {},
                            "relationships": {}
                        }
                        
                        # Sauvegarder le personnage
                        st.session_state.selected_character = character_data
                        
                        # Générer un message d'introduction avec le LLM
                        try:
                            # Préparer le contexte pour le LLM
                            character_context = f"""
Nouveau personnage créé :
- Nom: {name}
- Race: {race}
- Classe: {char_class}
- Niveau: 1
- Attributs: Force {strength}, Dextérité {dexterity}, Constitution {constitution}, Intelligence {intelligence}, Sagesse {wisdom}, Charisme {charisma}
- Points de vie: {hp_max}
- Description: {description}
- Inventaire: Épée rouillée, Bourse vide, Rations de voyage
- Localisation: Capitale Royale
- Contexte: Début d'aventure dans l'univers de Pangée
                            """
                            
                            # Utiliser le GameMaster complet pour générer l'introduction
                            try:
                                # Charger la session dans le GameMaster
                                game_master.load_session(st.session_state.session_id)
                                
                                # Créer un prompt d'introduction utilisant tout le contexte
                                introduction_prompt = f"""
Tu es un Maître de Jeu expert pour l'univers de Pangée. Un nouveau personnage vient d'être créé :

{character_context}

Utilise tout le contexte de l'univers de Pangée, les règles du jeu, et la base de connaissances pour générer un message d'introduction immersif qui :

1. Accueille chaleureusement le personnage avec son nom et sa race/classe
2. Décrit l'environnement de départ avec des descriptions sensorielles riches
3. Intègre l'univers de Pangée (conflits, factions, mystères, géographie)
4. Présente les attributs du personnage de manière narrative
5. Propose des choix d'actions variés et intéressants
6. Utilise le ton narratif immersif d'un MJ expérimenté
7. Crée une atmosphère engageante pour commencer l'aventure

IMPORTANT : Pour les options d'action, utilise EXACTEMENT ce format :
**Que souhaitez-vous faire ?**
- [Option 1]
- [Option 2] 
- [Option 3]
- [Option 4]

Format : Message direct du MJ au joueur, sans métadonnées.
                                """
                                
                                # Utiliser le système complet du GameMaster
                                messages = [{"role": "user", "content": introduction_prompt}]
                                
                                # Popup d'attente avec curseur qui tourne
                                with st.spinner("🎭 Le MJ génère votre introduction personnalisée..."):
                                    # Générer avec le LLM du GameMaster (utilise le modèle configuré)
                                    llm_response = game_master.llm_client.chat_completion(
                                        messages=messages,
                                        system_prompt=None
                                    )
                                
                                # Ajouter le message généré à l'historique
                                session_manager.add_message(
                                    st.session_state.session_id,
                                    "assistant",
                                    llm_response.content,
                                    {"type": "character_introduction", "character": name}
                                )
                                
                            except Exception as llm_error:
                                # Pas de fallback - afficher l'erreur directement
                                st.error(f"❌ **ERREUR LLM :** {llm_error}")
                                st.error("🔧 **Le LLM ne fonctionne pas !** Vérifiez votre configuration API.")
                                st.stop()  # Arrêter l'exécution pour forcer l'utilisateur à corriger
                                
                        except Exception as e:
                            st.warning(f"Message d'introduction non généré: {e}")
                        
                        st.success(f"🎉 Personnage {name} créé avec succès !")
                        st.balloons()
                        st.session_state.character_creation_mode = False
                        st.rerun()
                    else:
                        st.warning("⚠️ Veuillez remplir tous les champs obligatoires")
            
            with col2:
                if st.form_submit_button("❌ Annuler", use_container_width=True):
                    st.session_state.character_creation_mode = False
                    st.rerun()


def main():
    """Fonction principale de l'application"""
    st.set_page_config(
        page_title="Maître de Jeu IA - Pangée",
        page_icon="🎲",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # CSS simplifié
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.5rem;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialiser l'état de la session
    init_session_state()
    
    # Interface simplifiée
    if not st.session_state.session_id:
        # Écran d'accueil
        display_welcome_screen()
    else:
        # Interface de jeu
        display_game_interface()
    
    # Fenêtre de log en bas
    display_log_window()


def display_log_window():
    """Affiche la fenêtre de log en bas de l'interface"""
    st.markdown("---")
    
    # Créer un expander pour le log
    with st.expander("🔍 Log du Système", expanded=False):
        # Informations de session
        st.markdown("### 📊 État du Système")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Session:**")
            if st.session_state.session_id:
                st.success(f"✅ Active: {st.session_state.session_id[:8]}...")
            else:
                st.warning("❌ Aucune session")
        
        with col2:
            st.markdown("**Personnage:**")
            if st.session_state.selected_character:
                char = st.session_state.selected_character
                st.success(f"✅ {char['name']} ({char['race']} {char['class']})")
            else:
                st.warning("❌ Aucun personnage")
        
        with col3:
            st.markdown("**GameMaster:**")
            try:
                if game_master.current_session_id:
                    st.success(f"✅ Chargé: {game_master.current_session_id[:8]}...")
                else:
                    st.info("ℹ️ Non initialisé")
            except:
                st.error("❌ Erreur de chargement")
        
        # Historique des actions récentes
        st.markdown("### 📝 Actions Récentes")
        
        try:
            if st.session_state.session_id:
                # Récupérer les derniers messages
                messages = session_manager.get_session_history(st.session_state.session_id, limit=5)
                
                if messages:
                    for i, message in enumerate(reversed(messages)):
                        timestamp = getattr(message, 'timestamp', 'N/A')
                        role_icon = "👤" if message.role == "user" else "🎭" if message.role == "assistant" else "⚙️"
                        st.write(f"{role_icon} **{message.role.upper()}** ({timestamp}): {message.content[:100]}...")
                else:
                    st.info("Aucune action récente")
            else:
                st.info("Aucune session active")
        except Exception as e:
            st.error(f"Erreur chargement historique: {e}")
        
        # Statistiques du système
        st.markdown("### 📈 Statistiques")
        
        try:
            # Statistiques des dés
            dice_stats = dice_system.get_statistics()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**🎲 Dés:**")
                st.write(f"Total lancés: {dice_stats.get('total_rolls', 0)}")
                st.write(f"Critiques: {dice_stats.get('critical_successes', 0)}")
                st.write(f"Échecs: {dice_stats.get('critical_failures', 0)}")
            
            with col2:
                st.markdown("**📊 Moyennes:**")
                st.write(f"D20: {dice_stats.get('avg_d20', 0):.1f}")
                st.write(f"Total: {dice_stats.get('avg_total', 0):.1f}")
                
        except Exception as e:
            st.error(f"Erreur statistiques: {e}")
        
        # Informations techniques
        st.markdown("### 🔧 Informations Techniques")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**État Streamlit:**")
            st.write(f"Session ID: {st.session_state.get('session_id', 'None')}")
            st.write(f"Character Creation: {st.session_state.get('character_creation_mode', False)}")
            st.write(f"Selected Character: {st.session_state.get('selected_character', 'None')}")
        
        with col2:
            st.markdown("**Système:**")
            try:
                # Vérifier l'état des composants
                components_status = []
                
                # GameMaster
                try:
                    game_master.current_session_id
                    components_status.append("✅ GameMaster")
                except:
                    components_status.append("❌ GameMaster")
                
                # SessionManager
                try:
                    session_manager.get_all_sessions()
                    components_status.append("✅ SessionManager")
                except:
                    components_status.append("❌ SessionManager")
                
                # DiceSystem
                try:
                    dice_system.get_statistics()
                    components_status.append("✅ DiceSystem")
                except:
                    components_status.append("❌ DiceSystem")
                
                for status in components_status:
                    st.write(status)
                    
            except Exception as e:
                st.error(f"Erreur vérification: {e}")
        
        # Bouton de rafraîchissement
        if st.button("🔄 Actualiser le Log", use_container_width=True, key="refresh_log_btn"):
            st.rerun()


if __name__ == "__main__":
    main()
