import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import sqlite3
import plotly.express as px
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import base64
import os

# ==============================================================================
# 1. CONFIGURATION DE LA PAGE & LOGO OFFICIEL NADOR WEST MED (VERSION 02)
# ==============================================================================
st.set_page_config(
    page_title="Nador West Med - La DPM | Ressources Matérielles SM ISPO (v02)",
    page_icon="⚓",
    layout="wide",
    initial_sidebar_state="expanded"
)

LOGO_FILE = "logo.png"
DB_FILE = "dpm_nwm_ispo_officiel.db"
VERSION_DOC = "02"
DATE_EMISSION = "07/12/2026"
RESPONSABLE_NOM = "Capitaine Omar Dialmy"
RESPONSABLE_TITRE = "Pilote Responsable des Ressources Matérielles"
PMJ_NOM = "Commandant Ech-Cherki Tahori"
PMJ_TITRE = "Pilote Major (PMJ) — Directeur du Pilotage Maritime"
DG_NOM = "M. Jamal Benjelloun"
DG_TITRE = "Directeur Général — Nador West Med"


def generate_nwm_logo_png_bytes():
    """Charge le fichier logo.png s'il existe, sinon génère le logo Nador West Med."""
    for candidate in ["logo.png", "logo_clean.png", "image_315546.png", "nwm_logo.png"]:
        if os.path.exists(candidate):
            try:
                with open(candidate, "rb") as f:
                    return f.read()
            except Exception:
                pass

    w, h = 440, 210
    img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    # Arc orbital bleu marine officiel NWM (#0F2C59)
    draw.arc([14, 10, 195, 191], start=115, end=330, fill=(15, 44, 89, 255), width=6)

    # Sphère Nador West Med
    globe_box = [32, 28, 168, 164]
    draw.pieslice(globe_box, start=180, end=295, fill=(37, 99, 138, 255))
    draw.pieslice(globe_box, start=295, end=360, fill=(15, 44, 89, 255))
    draw.pieslice(globe_box, start=0, end=180, fill=(0, 151, 167, 255))

    # Lignes blanches croisées
    draw.arc([20, 48, 190, 195], start=195, end=340, fill=(255, 255, 255, 255), width=5)
    draw.arc([58, -10, 195, 180], start=115, end=235, fill=(255, 255, 255, 255), width=5)

    try:
        font_nador = ImageFont.truetype("DejaVuSans-Bold.ttf", 40)
        font_west = ImageFont.truetype("DejaVuSans-Bold.ttf", 31)
    except Exception:
        font_nador = ImageFont.load_default()
        font_west = ImageFont.load_default()

    draw.text((118, 118), "NADOR", fill=(37, 99, 138, 255), font=font_nador)
    draw.text((118, 162), "WEST MED", fill=(15, 44, 89, 255), font=font_west)

    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def get_logo_base64():
    return base64.b64encode(generate_nwm_logo_png_bytes()).decode("utf-8")


# ==============================================================================
# 2. FEUILLE DE STYLE INSTITUTIONNELLE — THÈME MARINE OFFICIEL NWM (CLASSIQUE ÉPURÉ)
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
        max-width: 97%;
    }

    /* En-tête officiel Marine Officiel NWM (Classique épuré sur fond blanc) */
    .nwm-header {
        background: #ffffff;
        color: #0f2c59;
        padding: 1.15rem 1.6rem;
        border-radius: 10px;
        border: 1px solid #cbd5e1;
        border-bottom: 3px solid #0f2c59;
        box-shadow: 0 3px 12px rgba(15, 44, 89, 0.06);
        margin-bottom: 1.4rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .nwm-header-left {
        display: flex;
        align-items: center;
        gap: 1.3rem;
    }
    .nwm-logo-wrapper {
        background: #ffffff;
        padding: 0.25rem 0.5rem;
        display: flex;
        align-items: center;
    }
    .nwm-eyebrow {
        color: #25638a;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.9px;
        text-transform: uppercase;
        margin-bottom: 0.15rem;
    }
    .nwm-header h1 {
        color: #0f2c59;
        font-size: 1.38rem;
        font-weight: 800;
        margin: 0;
    }
    .nwm-header p {
        color: #475569;
        font-size: 0.88rem;
        margin: 0.2rem 0 0 0;
    }
    .nwm-ref-box {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        padding: 0.55rem 1rem;
        border-radius: 8px;
        text-align: right;
        font-size: 0.79rem;
        color: #1e293b;
        line-height: 1.45;
    }
    .nwm-ref-box strong {
        color: #0f2c59;
    }

    /* Cartes d'indicateurs SM ISPO épurées */
    .metric-card {
        background: #ffffff;
        border-radius: 10px;
        padding: 1.1rem 1.25rem;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #0f2c59;
        box-shadow: 0 2px 8px rgba(15, 44, 89, 0.03);
        margin-bottom: 0.8rem;
    }
    .metric-card.maritime { border-top-color: #25638a; }
    .metric-card.success { border-top-color: #059669; }
    .metric-card.warning { border-top-color: #d97706; background: #fffdf7; }
    .metric-card.danger { border-top-color: #dc2626; background: #fffafa; }
    .metric-label {
        font-size: 0.76rem;
        font-weight: 700;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    .metric-value {
        font-size: 1.55rem;
        font-weight: 800;
        color: #0f2c59;
        margin: 0.25rem 0;
    }
    .metric-sub {
        font-size: 0.79rem;
        color: #475569;
    }

    /* Bandeau de titre des formulaires */
    .section-title {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-left: 4px solid #0f2c59;
        padding: 0.7rem 1.15rem;
        border-radius: 8px;
        margin-bottom: 1.1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .section-title h3 {
        margin: 0;
        font-size: 1.06rem;
        color: #0f2c59;
        font-weight: 700;
    }
    .section-badge {
        background: #e2e8f0;
        color: #0f2c59;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 6px;
    }

    /* Pied de page sobre */
    .nwm-footer {
        margin-top: 2.5rem;
        padding: 1rem;
        background: #f8fafc;
        border-top: 2px solid #cbd5e1;
        text-align: center;
        color: #475569;
        font-size: 0.8rem;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 3. BASE DE DONNÉES SQLITE, MIGRATION AUTO V01 -> V02 & DONNÉES RÉELLES
# ==============================================================================
conn = sqlite3.connect(DB_FILE, check_same_thread=False)
c = conn.cursor()


def ensure_column(table_name, col_name, col_def):
    """Ajoute une colonne en douceur si la base provient de la Version 01."""
    c.execute(f"PRAGMA table_info({table_name})")
    existing_cols = [row[1] for row in c.fetchall()]
    if col_name not in existing_cols:
        c.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}")


def init_db():
    # DPM_FO_23_02 : Registre des Infrastructures de La DPM
    c.execute('''CREATE TABLE IF NOT EXISTS fo23_infrastructures (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        infrastructure TEXT,
        etat_general TEXT DEFAULT 'Bon',
        besoins_reparation TEXT,
        reparations_commentaire TEXT,
        reparations_cout REAL,
        criticite TEXT,
        date_mise_a_jour DATE,
        observations TEXT
    )''')
    ensure_column("fo23_infrastructures", "etat_general", "TEXT DEFAULT 'Bon'")

    # DPM_FO_24_02 & DPM_FO_25_02 : Ameublement, Vigie & Autres Équipements
    c.execute('''CREATE TABLE IF NOT EXISTS fo24_25_equipements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        classe TEXT,
        article TEXT,
        reference_serie TEXT,
        cout_estime REAL,
        util_etat TEXT,
        util_quantite INTEGER,
        util_emplacement TEXT,
        stock_quantite INTEGER,
        stock_localisation TEXT,
        qte_manquante INTEGER DEFAULT 0,
        besoin_achat TEXT,
        besoin_reparation TEXT,
        date_reception DATE,
        echeance_garantie DATE,
        observations TEXT
    )''')
    ensure_column("fo24_25_equipements", "qte_manquante", "INTEGER DEFAULT 0")

    # DPM_FO_26_02 & DPM_FO_27_02 : Consommations Générales et Pharmaceutiques
    c.execute('''CREATE TABLE IF NOT EXISTS fo26_27_consommables (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        categorie TEXT,
        article TEXT,
        emplacement TEXT,
        debut_qte INTEGER,
        debut_prix_unit REAL,
        debut_date_expir DATE,
        livre_qte INTEGER,
        livre_prix_unit REAL,
        fin_qte INTEGER,
        fin_prix_unit REAL,
        fin_date_expir DATE,
        observations TEXT
    )''')

    # DPM_FO_28_02 : Registre de Consommation et Disponibilité des Pilotines
    c.execute('''CREATE TABLE IF NOT EXISTS fo28_pilotine (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom_pilotine TEXT,
        debut_date DATE,
        debut_gasoil REAL,
        debut_lubrif REAL,
        livre_date DATE,
        livre_gasoil REAL,
        livre_lubrif REAL,
        fin_date DATE,
        fin_gasoil REAL,
        fin_lubrif REAL,
        heures_marche REAL DEFAULT 0.0,
        jours_indispo REAL DEFAULT 0.0,
        controle_facture_5j TEXT DEFAULT 'Validé',
        num_facture TEXT DEFAULT '',
        observations TEXT
    )''')
    ensure_column("fo28_pilotine", "heures_marche", "REAL DEFAULT 0.0")
    ensure_column("fo28_pilotine", "jours_indispo", "REAL DEFAULT 0.0")
    ensure_column("fo28_pilotine", "controle_facture_5j", "TEXT DEFAULT 'Validé'")
    ensure_column("fo28_pilotine", "num_facture", "TEXT DEFAULT ''")

    # DPM_FO_29_02 : Registre des EPIs (Enrichi suivi nominatif & servicing SOLAS/MED)
    c.execute('''CREATE TABLE IF NOT EXISTS fo29_epis (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        article TEXT,
        num_serie TEXT DEFAULT '',
        affectation_pilote TEXT DEFAULT 'Station / Stock',
        util_nombre INTEGER,
        util_etat TEXT,
        date_mise_en_service DATE,
        dernier_servicing DATE,
        util_echeance DATE,
        util_cout REAL,
        stock_nombre INTEGER,
        stock_etat TEXT,
        stock_echeance DATE,
        stock_cout REAL,
        stock_local TEXT,
        besoin_achat TEXT,
        besoin_maintenance TEXT,
        observations TEXT
    )''')
    ensure_column("fo29_epis", "num_serie", "TEXT DEFAULT ''")
    ensure_column("fo29_epis", "affectation_pilote", "TEXT DEFAULT 'Station / Stock'")
    ensure_column("fo29_epis", "date_mise_en_service", "DATE")
    ensure_column("fo29_epis", "dernier_servicing", "DATE")

    # DPM_FO_30_02 : Formulaire de Préparation du Budget de La DPM (OPEX / CAPEX / Réserve 5 %)
    c.execute('''CREATE TABLE IF NOT EXISTS fo30_budget_lignes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type_ligne TEXT,
        classe_rubrique TEXT,
        article_investissement TEXT,
        justification TEXT,
        prix_unitaire_estime REAL,
        besoin_unites_estime REAL,
        cout_estime_n REAL,
        cout_engage REAL DEFAULT 0.0,
        qte_annee_prec REAL,
        cout_annee_prec REAL,
        hors_fixe TEXT DEFAULT 'Oui',
        observations TEXT
    )''')
    ensure_column("fo30_budget_lignes", "cout_engage", "REAL DEFAULT 0.0")
    ensure_column("fo30_budget_lignes", "hors_fixe", "TEXT DEFAULT 'Oui'")

    # NOUVEAU DPM_FO_31_02 : Registre des Équipements Critiques (VHF ATEX, PPU, Simulateur)
    c.execute('''CREATE TABLE IF NOT EXISTS fo31_equipements_critiques (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        categorie TEXT,
        identifiant TEXT,
        modele_ref TEXT,
        num_serie_licence TEXT,
        affectation TEXT,
        etat TEXT,
        date_mise_en_service DATE,
        prochaine_echeance DATE,
        cout_mad REAL DEFAULT 0.0,
        fournisseur TEXT,
        observations TEXT
    )''')

    # NOUVEAU DPM_FO_32_02 : Fiche de Contrôle à la Réception et Évaluation Fournisseur
    c.execute('''CREATE TABLE IF NOT EXISTS fo32_controle_reception (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fournisseur TEXT,
        num_da_bc TEXT,
        num_bl_facture TEXT,
        date_reception DATE,
        lieu_livraison TEXT,
        classe_pr02 TEXT,
        ctrl_quantites TEXT,
        ctrl_specs_cl06 TEXT,
        ctrl_certificats TEXT,
        ctrl_series_exp TEXT,
        ctrl_etat_emballage TEXT,
        ctrl_saisie_erp TEXT,
        decision_reception TEXT,
        eval_fournisseur TEXT,
        observations TEXT
    )''')

    # DPM_CL_06_02 & DPM_CL_07_02 : Checklists Spécifications d'Achat & Maintenance
    c.execute('''CREATE TABLE IF NOT EXISTS cl06_07_checklists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type_checklist TEXT,
        equipement_rubrique TEXT,
        specifications_achat TEXT,
        recommandations_utilisation TEXT,
        recommandations_maintenance TEXT,
        observations TEXT
    )''')
    conn.commit()


def seed_initial_data():
    """Pré-charge les données réelles validées (VHF ATEX SOREMAR, checklists v02, contrôle réception)."""
    # 1. DPM_FO_31_02 : 10 VHF ATEX Motorola DP4801 Ex + 15 batteries + accessoires
    c.execute("SELECT COUNT(*) FROM fo31_equipements_critiques")
    if c.fetchone()[0] == 0:
        serials_vhf = [
            "627RBX0048", "627RBX0057", "627RBX0067", "627RBX0104", "627TUT2578",
            "627RBX0029", "627RBX0033", "627RBX0035", "627RBX0039", "627RBX0045"
        ]
        for idx, sn in enumerate(serials_vhf, start=1):
            c.execute('''INSERT INTO fo31_equipements_critiques (
                categorie, identifiant, modele_ref, num_serie_licence,
                affectation, etat, date_mise_en_service, prochaine_echeance,
                cout_mad, fournisseur, observations
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?)''', (
                "VHF ATEX",
                f"VHF ATEX #{idx:02d}",
                "Motorola DP4801 Ex",
                sn,
                "Station / Pilotes",
                "Opérationnel",
                "2026-10-15",
                "2027-10-15",
                15800.00,
                "SOREMAR",
                "BC N°20260014 | BL-CAS2610/0453 | Facture F-RAD26/0024 | PV du 15/10/2026 (Contrôle annuel & garantie 2 ans)"
            ))

        c.execute('''INSERT INTO fo31_equipements_critiques (
            categorie, identifiant, modele_ref, num_serie_licence,
            affectation, etat, date_mise_en_service, prochaine_echeance,
            cout_mad, fournisseur, observations
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?)''', (
            "VHF ATEX",
            "Lot 15 Batteries ATEX",
            "Batteries Li-Ion ATEX DP4401",
            "Code C0113530",
            "10 en service / 5 Magasin DPM",
            "Opérationnel",
            "2026-10-15",
            "2028-10-15",
            57750.00,
            "SOREMAR",
            "BC N°20260014 | Facture F-RAD26/0024 (15 unités x 3 850,00 MAD HT)"
        ))

        c.execute('''INSERT INTO fo31_equipements_critiques (
            categorie, identifiant, modele_ref, num_serie_licence,
            affectation, etat, date_mise_en_service, prochaine_echeance,
            cout_mad, fournisseur, observations
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?)''', (
            "VHF ATEX",
            "Lot Accessoires VHF ATEX",
            "10 Housses FUNDA DURA + 10 Micros IMPRES ATEX",
            "C0126461 / C0326460",
            "Station / Pilotes",
            "Opérationnel",
            "2026-10-15",
            "2027-10-15",
            0.00,
            "SOREMAR",
            "Inclus dans livraison BC N°20260014 / BL-CAS2610/0453"
        ))

    # 2. DPM_FO_32_02 : Fiche de contrôle à la réception réelle (SOREMAR)
    c.execute("SELECT COUNT(*) FROM fo32_controle_reception")
    if c.fetchone()[0] == 0:
        c.execute('''INSERT INTO fo32_controle_reception (
            fournisseur, num_da_bc, num_bl_facture, date_reception, lieu_livraison, classe_pr02,
            ctrl_quantites, ctrl_specs_cl06, ctrl_certificats, ctrl_series_exp,
            ctrl_etat_emballage, ctrl_saisie_erp, decision_reception, eval_fournisseur, observations
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            "SOREMAR",
            "BC N°20260014",
            "BL-CAS2610/0453 / Facture F-RAD26/0024",
            "2026-10-15",
            "Station de Pilotage — Nador West Med",
            "VHF / PPU / Simulateur",
            "Conforme", "Conforme", "Conforme", "Conforme", "Conforme", "Conforme",
            "Acceptée sans réserve",
            "Satisfaisant",
            "Réception complète : 10 VHF Motorola DP4801 Ex + 15 batteries + accessoires (215 750,00 MAD TTC). PV signé le 15/10/2026."
        ))

    # 3. DPM_CL_06_02 & DPM_CL_07_02 : 7 rubriques officielles v02 pré-remplies
    c.execute("SELECT COUNT(*) FROM cl06_07_checklists")
    if c.fetchone()[0] <= 1:
        # Si base vierge ou ancienne base v01 avec seulement 1 ligne, on charge le référentiel complet v02
        c.execute("DELETE FROM cl06_07_checklists")
        cl_rows = [
            (
                "DPM_CL_06_02 & DPM_CL_07_02",
                "Radios Portatives VHF ATEX",
                "Certification ATEX marine (ex. Motorola DP4801 Ex ou équivalent), étanchéité IP67/IP68, canaux maritimes internationaux + canaux privés NWM, batterie Li-Ion ATEX de rechange, micro-haut-parleur déporté ATEX, clip ceinture renforcé et chargeur individuel/multiple.",
                "Vérifier le niveau de charge et le canal portuaire avant chaque embarquement ; ne jamais ouvrir le boîtier ni changer la batterie en zone ATEX ; utiliser le micro déporté.",
                "Rinçage doux à l'eau claire si exposition embruns ; contrôle annuel d'étanchéité, d'antenne et de puissance ; remplacement cyclique des batteries tous les 2 à 3 ans (suivi FO_31_02).",
                "Fournisseur actif : SOREMAR (BC N°20260014)"
            ),
            (
                "DPM_CL_06_02 & DPM_CL_07_02",
                "Gilets de sauvetage (EPIs 275 N)",
                "Gilet gonflable automatique 275 N certifié SOLAS / MED (Wheelmark), déclencheur hydrostatique (type Hammar ou équivalent), double chambre, feu flash SOLAS, sifflet, sangle sous-cutale, harnais intégré et compatibilité balise AIS/PLB.",
                "Inspection visuelle avant chaque garde (témoin vert déclencheur, sangles, boucles, feu) ; port systématique lors de tout transfert sur pilotine et échelle de pilote.",
                "Servicing annuel obligatoire en station agréée SOLAS/MED (test de pression, cartouche CO2, déclencheur, certificat d'inspection enregistré sur FO_29_02 et ERP).",
                "Exigence réglementaire SOLAS / MED"
            ),
            (
                "DPM_CL_06_02 & DPM_CL_07_02",
                "Casques & autres EPIs pilotes",
                "Casque de sécurité maritime à jugulaire 4 points (norme EN 397 / EN 12492), lampe frontale ATEX Zone 1, chaussures antidérapantes pont humide normées S3 SRC, gants de préhension échelle de pilote et workwear haute visibilité normé EN ISO 20471.",
                "Port obligatoire conforme aux consignes sécurité de La DPM lors de chaque embarquement / débarquement et déplacement sur quai.",
                "Contrôle visuel mensuel de l'intégrité (coque, jugulaire, semelles, bandes réfléchissantes) et remplacement immédiat en cas de choc ou d'usure (suivi FO_29_02).",
                "Dotation nominative pilotes"
            ),
            (
                "DPM_CL_06_02 & DPM_CL_07_02",
                "Systèmes PPU & Logiciels (SEAiq / Qastor & ENC)",
                "Capteur GNSS/RTK haute précision (cap, position, ROT), boîtier étanche IP67 autonome (≥ 10 h), tablette durcie IP67 lisible plein soleil, licences logicielles professionnelles (SEAiq Pilot Enterprise ou QPS Qastor) et abonnement cartes officielles ENC (S-57/S-63/S-102).",
                "Vérifier la validité des cellules ENC et la charge complète avant mission ; contrôler la cohérence cap/position dès la mise en route en passerelle.",
                "Mise à jour hebdomadaire des cartes ENC ; renouvellement annuel des licences (SEAiq/Qastor) ; calibration annuelle des capteurs et contrôle des câbles/connecteurs (FO_31_02).",
                "Déploiement prévu 2027 (8 unités)"
            ),
            (
                "DPM_CL_06_02 & DPM_CL_07_02",
                "Simulateur de pilotage",
                "Solution Desktop ou supérieure avec modèles hydrodynamiques réalistes (ULCV, méthaniers LNG, pétroliers, vraquiers), base portuaire 3D/bathymétrique exacte de Nador West Med, postes remorqueurs, garantie 1re année et Maintenance Agreement pluriannuel.",
                "Utilisation encadrée selon scénarios validés par le PMJ ; consignation des heures d'utilisation et de toute anomalie logicielle ou matérielle.",
                "Exécution du contrat annuel de maintenance (Maintenance Agreement), mises à jour logicielles et actualisation de la base portuaire NWM après chaque dragage ou nouvel ouvrage.",
                "Acquisition planifiée 2028"
            ),
            (
                "DPM_CL_06_02 & DPM_CL_07_02",
                "Parc des Pilotines (Affrètement)",
                "Unités neuves certifiées à la construction par une société de classification membre de l'IACS, conformité réglementation nationale, capacité ≥ 5 personnes hors équipage, port d'attache Nador West Med, défense périmétrique adaptée et équipements SMDSM/AIS complets.",
                "Contrôle visuel de sécurité avant appareillage ; respect de la capacité d'emport et des procédures d'accostage navire.",
                "Suivi mensuel des consommations FO/LO, heures de marche et jours d'indisponibilité sur FO_28_02 (franchise ≤ 15 j/an) ; contrôle certificats IACS ; vérification factures soutes sous 5 jours (Annexes A6 & A15).",
                "Clauses contractuelles Annexes A6 & A15"
            ),
            (
                "DPM_CL_06_02 & DPM_CL_07_02",
                "Infirmerie & Sécurité (DEA)",
                "Défibrillateur Automatisé Externe (DEA) certifié CE avec électrodes adultes et batterie longue durée, armoire pharmacie fermant à clé et trousses étanches de premiers secours conformes aux normes maritimes.",
                "Accès réservé au personnel autorisé ; déclaration immédiate de toute utilisation de matériel médical pour réapprovisionnement.",
                "Contrôle mensuel des dates de péremption (FO_27_02) et du voyant d'état du DEA ; remplacement préventif des électrodes et batteries avant échéance.",
                "Suivi mensuel FO_27_02"
            ),
        ]
        c.executemany('''INSERT INTO cl06_07_checklists (
            type_checklist, equipement_rubrique, specifications_achat,
            recommandations_utilisation, recommandations_maintenance, observations
        ) VALUES (?,?,?,?,?,?)''', cl_rows)

    # 4. DPM_FO_30_02 : Ligne budgétaire initiale VHF réelle si table vide
    c.execute("SELECT COUNT(*) FROM fo30_budget_lignes")
    if c.fetchone()[0] == 0:
        c.execute('''INSERT INTO fo30_budget_lignes (
            type_ligne, classe_rubrique, article_investissement, justification,
            prix_unitaire_estime, besoin_unites_estime, cout_estime_n, cout_engage,
            qte_annee_prec, cout_annee_prec, hors_fixe, observations
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', (
            "CAPEX — Investissements",
            "Radios Portatives VHF ATEX",
            "Acquisition de 10 Radios VHF portatives marines ATEX + 15 Batteries de rechange",
            "Dotation des équipements critiques de radiocommunication VHF ATEX de La DPM",
            21575.00, 10.0, 215750.00, 215750.00,
            0.0, 0.0, "Oui",
            "BC N°20260014 - Facture SOREMAR F-RAD26/0024 (215 750,00 MAD TTC)"
        ))

    conn.commit()


init_db()
seed_initial_data()


def parse_date_safe(val):
    try:
        if pd.isna(val) or not str(val).strip():
            return date.today()
        return pd.to_datetime(val).date()
    except Exception:
        return date.today()


def is_opex_line(type_ligne):
    s = str(type_ligne or "").lower()
    return ("opex" in s) or ("consommation" in s) or ("fonctionnement" in s)


# ==============================================================================
# 4. MOTEUR D'EXPORT EXCEL OFFICIEL NADOR WEST MED — VERSION 02 (FO_23 À FO_32)
# ==============================================================================
def get_official_styles(workbook):
    return {
        'org_box': workbook.add_format({
            'bold': True, 'font_size': 9, 'font_color': '#0F2C59',
            'align': 'center', 'valign': 'bottom', 'border': 1, 'border_color': '#CBD5E1',
            'bg_color': '#FFFFFF', 'text_wrap': True
        }),
        'title_box': workbook.add_format({
            'bold': True, 'font_size': 12, 'font_color': '#0F2C59',
            'align': 'center', 'valign': 'vcenter', 'border': 1, 'border_color': '#CBD5E1',
            'bottom': 2, 'bottom_color': '#0F2C59',
            'bg_color': '#FFFFFF', 'text_wrap': True
        }),
        'ref_box': workbook.add_format({
            'bold': True, 'font_size': 9, 'font_color': '#0F2C59',
            'align': 'left', 'valign': 'vcenter', 'border': 1, 'border_color': '#CBD5E1',
            'bg_color': '#F8FAFC', 'text_wrap': True
        }),
        'th_main': workbook.add_format({
            'bold': True, 'font_size': 9.5, 'font_color': '#0F2C59',
            'align': 'center', 'valign': 'vcenter', 'border': 1, 'border_color': '#CBD5E1',
            'bottom': 2, 'bottom_color': '#25638A',
            'bg_color': '#F1F5F9', 'text_wrap': True
        }),
        'th_sub': workbook.add_format({
            'bold': True, 'font_size': 9, 'font_color': '#25638A',
            'align': 'center', 'valign': 'vcenter', 'border': 1, 'border_color': '#CBD5E1',
            'bg_color': '#F8FAFC', 'text_wrap': True
        }),
        'section_banner': workbook.add_format({
            'bold': True, 'font_size': 10, 'font_color': '#FFFFFF',
            'align': 'left', 'valign': 'vcenter', 'border': 1, 'border_color': '#0F2C59',
            'bg_color': '#0F2C59'
        }),
        'td_text': workbook.add_format({
            'font_size': 9, 'font_color': '#1E293B', 'align': 'left', 'valign': 'vcenter',
            'border': 1, 'border_color': '#CBD5E1', 'text_wrap': True
        }),
        'td_center': workbook.add_format({
            'font_size': 9, 'font_color': '#1E293B', 'align': 'center', 'valign': 'vcenter',
            'border': 1, 'border_color': '#CBD5E1', 'text_wrap': True
        }),
        'td_num': workbook.add_format({
            'font_size': 9, 'font_color': '#1E293B', 'align': 'right', 'valign': 'vcenter',
            'border': 1, 'border_color': '#CBD5E1', 'num_format': '#,##0'
        }),
        'td_curr': workbook.add_format({
            'font_size': 9, 'font_color': '#1E293B', 'align': 'right', 'valign': 'vcenter',
            'border': 1, 'border_color': '#CBD5E1', 'num_format': '#,##0.00'
        }),
        'footer_label': workbook.add_format({
            'bold': True, 'font_size': 9.5, 'font_color': '#0F2C59',
            'align': 'left', 'valign': 'vcenter', 'border': 1, 'border_color': '#CBD5E1',
            'bg_color': '#F1F5F9', 'text_wrap': True
        }),
        'footer_val': workbook.add_format({
            'bold': True, 'font_size': 9.5, 'font_color': '#0F2C59',
            'align': 'right', 'valign': 'vcenter', 'border': 1, 'border_color': '#CBD5E1',
            'bg_color': '#E2E8F0', 'num_format': '#,##0.00'
        }),
        'sign_box': workbook.add_format({
            'bold': True, 'italic': True, 'font_size': 9, 'font_color': '#0F2C59',
            'align': 'center', 'valign': 'vcenter', 'border': 1, 'border_color': '#CBD5E1',
            'bg_color': '#F8FAFC', 'text_wrap': True
        })
    }


def draw_official_header(ws, styles, doc_code, doc_title, total_cols, emission_date=DATE_EMISSION):
    ws.set_landscape()
    ws.set_paper(9)
    ws.fit_to_pages(1, 0)
    ws.set_row(0, 24)
    ws.set_row(1, 24)
    ws.set_row(2, 24)

    left_end = max(1, min(2, total_cols - 3))
    right_start = max(left_end + 1, total_cols - 2)

    ws.merge_range(0, 0, 2, left_end - 1, "NADOR WEST MED — La DPM", styles['org_box'])
    ws.merge_range(0, left_end, 2, right_start - 1, f"SM ISPO — {doc_title}", styles['title_box'])
    ws.merge_range(
        0, right_start, 2, total_cols - 1,
        f"Réf. : {doc_code}\nVersion {VERSION_DOC} | {emission_date}\nPage : 1/1",
        styles['ref_box']
    )

    try:
        logo_bytes = generate_nwm_logo_png_bytes()
        img_pil = Image.open(BytesIO(logo_bytes))
        _, h_px = img_pil.size
        scale = 50.0 / float(h_px)
        ws.insert_image(0, 0, "logo_nwm.png", {
            'image_data': BytesIO(logo_bytes),
            'x_offset': 8,
            'y_offset': 4,
            'x_scale': scale,
            'y_scale': scale,
            'object_position': 1
        })
    except Exception:
        pass


def write_visa_footer(ws, styles, row_idx, total_cols):
    ws.set_row(row_idx, 34)
    mid = max(1, total_cols // 2)
    ws.merge_range(
        row_idx, 0, row_idx, mid - 1,
        f"Établi par : {RESPONSABLE_NOM}\n{RESPONSABLE_TITRE}",
        styles['sign_box']
    )
    ws.merge_range(
        row_idx, mid, row_idx, total_cols - 1,
        f"Visé par : {PMJ_NOM}\n{PMJ_TITRE}",
        styles['sign_box']
    )


def build_sheet_fo23(workbook, styles):
    ws = workbook.add_worksheet("DPM_FO_23_02_Infrastructures")
    draw_official_header(ws, styles, "DPM_FO_23_02", "Registre des Infrastructures de La DPM", 6)
    for idx, w in enumerate([26, 14, 28, 28, 15, 26]):
        ws.set_column(idx, idx, w)

    ws.set_row(4, 26)
    headers = ["Infrastructure / Local", "État général", "Besoins de réparation identifiés", "Réparations réalisées (Description)", "Coût (MAD)", "Observations / Échéance"]
    for c_i, h in enumerate(headers):
        ws.write(4, c_i, h, styles['th_main'])

    df = pd.read_sql_query("SELECT * FROM fo23_infrastructures", conn)
    r = 5
    if df.empty:
        for _ in range(5):
            ws.set_row(r, 22)
            for col in range(6):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df.iterrows():
            ws.set_row(r, 24)
            ws.write(r, 0, row['infrastructure'], styles['td_text'])
            ws.write(r, 1, row.get('etat_general', 'Bon'), styles['td_center'])
            ws.write(r, 2, row['besoins_reparation'], styles['td_text'])
            ws.write(r, 3, row['reparations_commentaire'], styles['td_text'])
            ws.write(r, 4, float(row['reparations_cout'] or 0), styles['td_curr'])
            ws.write(r, 5, row['observations'], styles['td_text'])
            r += 1

    ws.set_row(r, 24)
    ws.merge_range(r, 0, r, 3, "Total des Réparations Réalisées (MAD) :", styles['footer_label'])
    ws.write(r, 4, float(df['reparations_cout'].sum() if not df.empty else 0), styles['footer_val'])
    ws.write(r, 5, "", styles['footer_label'])
    write_visa_footer(ws, styles, r + 2, 6)


def build_sheet_fo24_or_25(workbook, styles, sheet_name, doc_code, doc_title, df_subset):
    ws = workbook.add_worksheet(sheet_name[:31])
    draw_official_header(ws, styles, doc_code, doc_title, 10)
    for idx, w in enumerate([30, 14, 11, 11, 20, 11, 18, 12, 14, 28]):
        ws.set_column(idx, idx, w)

    ws.set_row(4, 24)
    ws.set_row(5, 22)
    ws.merge_range(4, 0, 5, 0, "Article / Désignation", styles['th_main'])
    ws.merge_range(4, 1, 5, 1, "Coût Estimé (MAD)", styles['th_main'])
    ws.merge_range(4, 2, 4, 4, "En utilisation", styles['th_main'])
    ws.write(5, 2, "État", styles['th_sub'])
    ws.write(5, 3, "Qté existante", styles['th_sub'])
    ws.write(5, 4, "Emplacement", styles['th_sub'])
    ws.merge_range(4, 5, 4, 6, "En Stock", styles['th_main'])
    ws.write(5, 5, "Qté stock", styles['th_sub'])
    ws.write(5, 6, "Localisation", styles['th_sub'])
    ws.merge_range(4, 7, 4, 8, "Besoins", styles['th_main'])
    ws.write(5, 7, "Qté manquante", styles['th_sub'])
    ws.write(5, 8, "Achat / Réparation", styles['th_sub'])
    ws.merge_range(4, 9, 5, 9, "Observations / Échéance", styles['th_main'])

    r = 6
    if df_subset.empty:
        for _ in range(5):
            ws.set_row(r, 22)
            for col in range(10):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df_subset.iterrows():
            ws.set_row(r, 24)
            besoin_txt = f"Achat: {row['besoin_achat']} | Rép: {row['besoin_reparation']}"
            ws.write(r, 0, row['article'], styles['td_text'])
            ws.write(r, 1, float(row['cout_estime'] or 0), styles['td_curr'])
            ws.write(r, 2, row['util_etat'], styles['td_center'])
            ws.write(r, 3, int(row['util_quantite'] or 0), styles['td_num'])
            ws.write(r, 4, row['util_emplacement'], styles['td_text'])
            ws.write(r, 5, int(row['stock_quantite'] or 0), styles['td_num'])
            ws.write(r, 6, row['stock_localisation'], styles['td_text'])
            ws.write(r, 7, int(row.get('qte_manquante', 0) or 0), styles['td_num'])
            ws.write(r, 8, besoin_txt, styles['td_center'])
            ws.write(r, 9, row['observations'], styles['td_text'])
            r += 1

    ws.set_row(r, 24)
    ws.write(r, 0, "Total Coût Estimé (MAD) :", styles['footer_label'])
    ws.write(r, 1, float(df_subset['cout_estime'].sum() if not df_subset.empty else 0), styles['footer_val'])
    ws.merge_range(r, 2, r, 9, "", styles['footer_label'])
    write_visa_footer(ws, styles, r + 2, 10)


def build_sheet_fo26(workbook, styles):
    ws = workbook.add_worksheet("DPM_FO_26_02_Conso_Generales")
    draw_official_header(ws, styles, "DPM_FO_26_02", "État des Consommations Générales de La DPM", 9)
    for i, w in enumerate([24, 18, 12, 12, 14, 12, 14, 16, 26]):
        ws.set_column(i, i, w)

    ws.set_row(4, 26)
    headers = ["Article", "Emplacement", "Stock début (Qté)", "PU (MAD)", "Livré période (Qté)", "Stock fin (Qté)", "Consommé (Qté)", "Coût conso (MAD)", "Observations"]
    for c_i, h in enumerate(headers):
        ws.write(4, c_i, h, styles['th_main'])

    df = pd.read_sql_query("SELECT * FROM fo26_27_consommables WHERE categorie='Consommations Générales (FO_26)'", conn)
    r = 5
    tot_conso = 0.0
    if df.empty:
        for _ in range(5):
            ws.set_row(r, 22)
            for col in range(9):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df.iterrows():
            ws.set_row(r, 22)
            c_deb = float(row['debut_qte']) * float(row['debut_prix_unit'])
            c_liv = float(row['livre_qte']) * float(row['livre_prix_unit'])
            c_fin = float(row['fin_qte']) * float(row['fin_prix_unit'])
            q_conso = int(row['debut_qte']) + int(row['livre_qte']) - int(row['fin_qte'])
            c_conso = (c_deb + c_liv) - c_fin
            tot_conso += c_conso

            ws.write(r, 0, row['article'], styles['td_text'])
            ws.write(r, 1, row['emplacement'], styles['td_text'])
            ws.write(r, 2, int(row['debut_qte']), styles['td_num'])
            ws.write(r, 3, float(row['debut_prix_unit']), styles['td_curr'])
            ws.write(r, 4, int(row['livre_qte']), styles['td_num'])
            ws.write(r, 5, int(row['fin_qte']), styles['td_num'])
            ws.write(r, 6, q_conso, styles['td_num'])
            ws.write(r, 7, c_conso, styles['td_curr'])
            ws.write(r, 8, row['observations'], styles['td_text'])
            r += 1

    ws.set_row(r, 24)
    ws.merge_range(r, 0, r, 6, "Coût Total des Consommations de la période (MAD) :", styles['footer_label'])
    ws.write(r, 7, tot_conso, styles['footer_val'])
    ws.write(r, 8, "", styles['footer_label'])
    write_visa_footer(ws, styles, r + 2, 9)


def build_sheet_fo27(workbook, styles):
    ws = workbook.add_worksheet("DPM_FO_27_02_Pharmacie")
    draw_official_header(ws, styles, "DPM_FO_27_02", "État des Consommations Pharmaceutiques de La DPM", 9)
    for i, w in enumerate([26, 16, 11, 13, 12, 11, 12, 15, 26]):
        ws.set_column(i, i, w)

    ws.set_row(4, 26)
    headers = ["Produit pharmaceutique / Trousse", "Emplacement", "Stock début", "Date exp.", "Livré période", "Stock fin", "Consommé", "Coût (MAD)", "Observations / Alerte DEA"]
    for c_i, h in enumerate(headers):
        ws.write(4, c_i, h, styles['th_main'])

    df = pd.read_sql_query("SELECT * FROM fo26_27_consommables WHERE categorie='Pharmacie (FO_27)'", conn)
    r = 5
    tot_conso = 0.0
    if df.empty:
        for _ in range(5):
            ws.set_row(r, 22)
            for col in range(9):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df.iterrows():
            ws.set_row(r, 22)
            c_deb = float(row['debut_qte']) * float(row['debut_prix_unit'])
            c_liv = float(row['livre_qte']) * float(row['livre_prix_unit'])
            c_fin = float(row['fin_qte']) * float(row['fin_prix_unit'])
            q_conso = int(row['debut_qte']) + int(row['livre_qte']) - int(row['fin_qte'])
            c_conso = (c_deb + c_liv) - c_fin
            tot_conso += c_conso

            ws.write(r, 0, row['article'], styles['td_text'])
            ws.write(r, 1, row['emplacement'], styles['td_text'])
            ws.write(r, 2, int(row['debut_qte']), styles['td_num'])
            ws.write(r, 3, str(row['fin_date_expir']), styles['td_center'])
            ws.write(r, 4, int(row['livre_qte']), styles['td_num'])
            ws.write(r, 5, int(row['fin_qte']), styles['td_num'])
            ws.write(r, 6, q_conso, styles['td_num'])
            ws.write(r, 7, c_conso, styles['td_curr'])
            ws.write(r, 8, row['observations'], styles['td_text'])
            r += 1

    ws.set_row(r, 24)
    ws.merge_range(r, 0, r, 6, "Coût Total des Consommations Pharmaceutiques (MAD) :", styles['footer_label'])
    ws.write(r, 7, tot_conso, styles['footer_val'])
    ws.write(r, 8, "", styles['footer_label'])
    write_visa_footer(ws, styles, r + 2, 9)


def build_sheet_fo28(workbook, styles):
    ws = workbook.add_worksheet("DPM_FO_28_02_Pilotines")
    draw_official_header(ws, styles, "DPM_FO_28_02", "Registre de Consommation et Disponibilité des Pilotines", 11)
    for i, w in enumerate([16, 13, 14, 14, 14, 15, 13, 13, 13, 16, 24]):
        ws.set_column(i, i, w)

    ws.set_row(4, 28)
    headers = [
        "Pilotine", "Date Fin / Mois", "Existant début (FO / LO)", "Livré période (FO / LO)",
        "Existant fin (FO / LO)", "Consommé (FO / LO)", "Heures de marche",
        "Conso moy. (L/h)", "Jours indispo.", "Contrôle soutes (5 j)", "Observations / N° Facture"
    ]
    for c_i, h in enumerate(headers):
        ws.write(4, c_i, h, styles['th_main'])

    df = pd.read_sql_query("SELECT * FROM fo28_pilotine", conn)
    r = 5
    tot_gas, tot_lub, tot_h, tot_indispo = 0.0, 0.0, 0.0, 0.0
    if df.empty:
        for _ in range(5):
            ws.set_row(r, 22)
            for col in range(11):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df.iterrows():
            ws.set_row(r, 24)
            c_gas = float(row['debut_gasoil'] or 0) + float(row['livre_gasoil'] or 0) - float(row['fin_gasoil'] or 0)
            c_lub = float(row['debut_lubrif'] or 0) + float(row['livre_lubrif'] or 0) - float(row['fin_lubrif'] or 0)
            hm = float(row.get('heures_marche', 0) or 0)
            ind = float(row.get('jours_indispo', 0) or 0)
            conso_h = (c_gas / hm) if hm > 0 else 0.0
            tot_gas += c_gas
            tot_lub += c_lub
            tot_h += hm
            tot_indispo += ind

            ws.write(r, 0, row['nom_pilotine'], styles['td_text'])
            ws.write(r, 1, str(row['fin_date']), styles['td_center'])
            ws.write(r, 2, f"{float(row['debut_gasoil'] or 0):,.0f} L / {float(row['debut_lubrif'] or 0):,.1f} L", styles['td_center'])
            ws.write(r, 3, f"{float(row['livre_gasoil'] or 0):,.0f} L / {float(row['livre_lubrif'] or 0):,.1f} L", styles['td_center'])
            ws.write(r, 4, f"{float(row['fin_gasoil'] or 0):,.0f} L / {float(row['fin_lubrif'] or 0):,.1f} L", styles['td_center'])
            ws.write(r, 5, f"{c_gas:,.0f} L / {c_lub:,.1f} L", styles['td_center'])
            ws.write(r, 6, hm, styles['td_curr'])
            ws.write(r, 7, conso_h, styles['td_curr'])
            ws.write(r, 8, ind, styles['td_curr'])
            ws.write(r, 9, str(row.get('controle_facture_5j', 'Validé')), styles['td_center'])
            nf = str(row.get('num_facture', '') or '')
            obs_txt = f"Fact. {nf} — {row['observations']}" if nf else str(row['observations'] or '')
            ws.write(r, 10, obs_txt, styles['td_text'])
            r += 1

    avg_conso_h = (tot_gas / tot_h) if tot_h > 0 else 0.0
    dispo_pct = max(0.0, ((365.0 - tot_indispo) / 365.0) * 100.0)
    ws.set_row(r, 26)
    ws.merge_range(r, 0, r, 4, f"Cumul Période — Gasoil : {tot_gas:,.1f} L | Lubrifiant : {tot_lub:,.1f} L", styles['footer_label'])
    ws.write(r, 5, f"Dispo : {dispo_pct:.1f} %", styles['footer_label'])
    ws.write(r, 6, tot_h, styles['footer_val'])
    ws.write(r, 7, avg_conso_h, styles['footer_val'])
    ws.write(r, 8, tot_indispo, styles['footer_val'])
    ws.merge_range(r, 9, r, 10, f"Franchise contractuelle : {tot_indispo:.1f} / 15 j/an (Annexes A6 & A15)", styles['footer_label'])
    write_visa_footer(ws, styles, r + 2, 11)


def build_sheet_fo29(workbook, styles):
    ws = workbook.add_worksheet("DPM_FO_29_02_EPIs")
    draw_official_header(ws, styles, "DPM_FO_29_02", "Registre des Équipements de Protection Individuelle (EPIs)", 10)
    for i, w in enumerate([22, 15, 20, 10, 11, 13, 13, 13, 13, 24]):
        ws.set_column(i, i, w)

    ws.set_row(4, 26)
    headers = [
        "Type d'EPI", "N° Série / Réf.", "Affectation (Pilote / Stock)", "Qté (Util/Stock)",
        "État", "Mise en service", "Dernier servicing", "Prochaine échéance",
        "Coût Total (MAD)", "Observations / Action"
    ]
    for c_i, h in enumerate(headers):
        ws.write(4, c_i, h, styles['th_main'])

    df = pd.read_sql_query("SELECT * FROM fo29_epis", conn)
    r = 5
    tot_cout = 0.0
    if df.empty:
        for _ in range(5):
            ws.set_row(r, 22)
            for col in range(10):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df.iterrows():
            ws.set_row(r, 22)
            ct = float(row['util_cout'] or 0) + float(row['stock_cout'] or 0)
            tot_cout += ct
            ws.write(r, 0, row['article'], styles['td_text'])
            ws.write(r, 1, str(row.get('num_serie', '') or ''), styles['td_center'])
            ws.write(r, 2, str(row.get('affectation_pilote', 'Station / Stock') or ''), styles['td_text'])
            ws.write(r, 3, f"{int(row['util_nombre'] or 0)} / {int(row['stock_nombre'] or 0)}", styles['td_center'])
            ws.write(r, 4, row['util_etat'], styles['td_center'])
            ws.write(r, 5, str(row.get('date_mise_en_service', '') or ''), styles['td_center'])
            ws.write(r, 6, str(row.get('dernier_servicing', '') or ''), styles['td_center'])
            ws.write(r, 7, str(row['util_echeance']), styles['td_center'])
            ws.write(r, 8, ct, styles['td_curr'])
            ws.write(r, 9, row['observations'], styles['td_text'])
            r += 1

    ws.set_row(r, 24)
    ws.merge_range(r, 0, r, 7, "Total Valeur EPIs Enregistrés (MAD) :", styles['footer_label'])
    ws.write(r, 8, tot_cout, styles['footer_val'])
    ws.write(r, 9, "", styles['footer_label'])
    write_visa_footer(ws, styles, r + 2, 10)


def build_sheet_fo30(workbook, styles):
    ws = workbook.add_worksheet("DPM_FO_30_02_Budget")
    draw_official_header(ws, styles, "DPM_FO_30_02", "Formulaire de Préparation du Budget de La DPM", 9)
    for i, w in enumerate([20, 28, 13, 10, 15, 15, 15, 14, 24]):
        ws.set_column(i, i, w)

    df = pd.read_sql_query("SELECT * FROM fo30_budget_lignes", conn)
    df_opex = df[df['type_ligne'].apply(is_opex_line)] if not df.empty else pd.DataFrame()
    df_capex = df[~df['type_ligne'].apply(is_opex_line)] if not df.empty else pd.DataFrame()

    # Partie 1 : OPEX
    r = 4
    ws.set_row(r, 24)
    ws.merge_range(r, 0, r, 8, "Partie 1 — Fonctionnement, Maintenances, Formations et Pilotines (OPEX)", styles['section_banner'])
    r += 1
    ws.set_row(r, 24)
    headers_opex = ["Classe DPM_PR_02", "Article / Poste OPEX", "PU (MAD)", "Qté", "Coût N (MAD)", "Engagé N (MAD)", "Réalisé N-1 (MAD)", "Variation (MAD)", "Observations"]
    for c_i, h in enumerate(headers_opex):
        ws.write(r, c_i, h, styles['th_main'])
    r += 1

    tot_opex_n, tot_opex_eng, tot_opex_prec = 0.0, 0.0, 0.0
    if df_opex.empty:
        for _ in range(3):
            ws.set_row(r, 20)
            for col in range(9):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df_opex.iterrows():
            ws.set_row(r, 22)
            cn = float(row['cout_estime_n'] or 0)
            ce = float(row.get('cout_engage', 0) or 0)
            cp = float(row['cout_annee_prec'] or 0)
            tot_opex_n += cn
            tot_opex_eng += ce
            tot_opex_prec += cp
            ws.write(r, 0, row['classe_rubrique'], styles['td_text'])
            ws.write(r, 1, row['article_investissement'], styles['td_text'])
            ws.write(r, 2, float(row['prix_unitaire_estime'] or 0), styles['td_curr'])
            ws.write(r, 3, float(row['besoin_unites_estime'] or 0), styles['td_num'])
            ws.write(r, 4, cn, styles['td_curr'])
            ws.write(r, 5, ce, styles['td_curr'])
            ws.write(r, 6, cp, styles['td_curr'])
            ws.write(r, 7, cn - cp, styles['td_curr'])
            ws.write(r, 8, row['observations'], styles['td_text'])
            r += 1

    ws.set_row(r, 22)
    ws.merge_range(r, 0, r, 3, "Sous-total OPEX (MAD) :", styles['footer_label'])
    ws.write(r, 4, tot_opex_n, styles['footer_val'])
    ws.write(r, 5, tot_opex_eng, styles['footer_val'])
    ws.write(r, 6, tot_opex_prec, styles['footer_val'])
    ws.write(r, 7, tot_opex_n - tot_opex_prec, styles['footer_val'])
    ws.write(r, 8, "", styles['footer_label'])
    r += 2

    # Partie 2 : CAPEX
    ws.set_row(r, 24)
    ws.merge_range(r, 0, r, 8, "Partie 2 — Investissements (CAPEX : Équipements critiques, EPIs, Simulateur, PPU, VHF, Vigie)", styles['section_banner'])
    r += 1
    ws.set_row(r, 24)
    ws.merge_range(r, 0, r, 1, "Classe DPM_PR_02", styles['th_main'])
    ws.merge_range(r, 2, r, 3, "Investissement prévu", styles['th_main'])
    ws.merge_range(r, 4, r, 5, "Justifications opérationnelles / SM ISPO", styles['th_main'])
    ws.write(r, 6, "Coût N (MAD)", styles['th_main'])
    ws.write(r, 7, "Engagé N (MAD)", styles['th_main'])
    ws.write(r, 8, "Observations", styles['th_main'])
    r += 1

    tot_capex_n, tot_capex_eng, tot_capex_prec = 0.0, 0.0, 0.0
    if df_capex.empty:
        for _ in range(3):
            ws.set_row(r, 22)
            ws.merge_range(r, 0, r, 1, "", styles['td_text'])
            ws.merge_range(r, 2, r, 3, "", styles['td_text'])
            ws.merge_range(r, 4, r, 5, "", styles['td_text'])
            ws.write(r, 6, "", styles['td_curr'])
            ws.write(r, 7, "", styles['td_curr'])
            ws.write(r, 8, "", styles['td_text'])
            r += 1
    else:
        for _, row in df_capex.iterrows():
            ws.set_row(r, 24)
            cn = float(row['cout_estime_n'] or 0)
            ce = float(row.get('cout_engage', 0) or 0)
            cp = float(row['cout_annee_prec'] or 0)
            tot_capex_n += cn
            tot_capex_eng += ce
            tot_capex_prec += cp
            ws.merge_range(r, 0, r, 1, row['classe_rubrique'], styles['td_text'])
            ws.merge_range(r, 2, r, 3, row['article_investissement'], styles['td_text'])
            ws.merge_range(r, 4, r, 5, row['justification'], styles['td_text'])
            ws.write(r, 6, cn, styles['td_curr'])
            ws.write(r, 7, ce, styles['td_curr'])
            ws.write(r, 8, row['observations'], styles['td_text'])
            r += 1

    ws.set_row(r, 22)
    ws.merge_range(r, 0, r, 5, "Sous-total CAPEX (MAD) :", styles['footer_label'])
    ws.write(r, 6, tot_capex_n, styles['footer_val'])
    ws.write(r, 7, tot_capex_eng, styles['footer_val'])
    ws.write(r, 8, "", styles['footer_label'])
    r += 2

    # Synthèse + Réserve 5 % hors forfait fixe
    base_hors_fixe = 0.0
    if not df.empty:
        mask_hf = df['hors_fixe'].fillna('Oui').astype(str).str.lower() == 'oui'
        base_hors_fixe = float(df[mask_hf]['cout_estime_n'].sum())
    reserve_5 = round(base_hors_fixe * 0.05, 2)
    soustotal_n = tot_opex_n + tot_capex_n
    total_budget_n = soustotal_n + reserve_5
    budget_prec = tot_opex_prec + tot_capex_prec
    total_eng = tot_opex_eng + tot_capex_eng
    taux_exec = (total_eng / soustotal_n * 100.0) if soustotal_n > 0 else 0.0

    ws.set_row(r, 26)
    ws.merge_range(r, 0, r, 1, f"Budget N-1 : {budget_prec:,.2f} MAD", styles['footer_label'])
    ws.merge_range(r, 2, r, 3, f"CAPEX+OPEX N : {soustotal_n:,.2f} MAD", styles['footer_label'])
    ws.merge_range(r, 4, r, 5, f"Réserve 5 % (hors fixe) : {reserve_5:,.2f} MAD", styles['footer_label'])
    ws.merge_range(r, 6, r, 7, f"TOTAL BUDGET N : {total_budget_n:,.2f} MAD", styles['footer_label'])
    ws.write(r, 8, f"Exécution : {taux_exec:.1f} %", styles['footer_label'])

    # Bloc 3 signatures (Responsable, PMJ, DG)
    r_sig = r + 2
    ws.set_row(r_sig, 36)
    ws.merge_range(r_sig, 0, r_sig, 2, f"Établi par : {RESPONSABLE_NOM}\n{RESPONSABLE_TITRE}", styles['sign_box'])
    ws.merge_range(r_sig, 3, r_sig, 5, f"Visé par : {PMJ_NOM}\n{PMJ_TITRE}", styles['sign_box'])
    ws.merge_range(r_sig, 6, r_sig, 8, f"Validé par : {DG_NOM}\n{DG_TITRE}", styles['sign_box'])


def build_sheet_fo31(workbook, styles):
    ws = workbook.add_worksheet("DPM_FO_31_02_Critiques")
    draw_official_header(ws, styles, "DPM_FO_31_02", "Registre des Équipements Critiques (VHF ATEX, PPU, Simulateur)", 9)
    for i, w in enumerate([16, 20, 22, 18, 18, 13, 13, 16, 26]):
        ws.set_column(i, i, w)

    ws.set_row(4, 26)
    headers = [
        "Catégorie", "Identifiant", "Modèle / Référence", "N° Série / Licence",
        "Affectation", "État", "Mise en service", "Prochaine échéance", "Fournisseur / Observations"
    ]
    for c_i, h in enumerate(headers):
        ws.write(4, c_i, h, styles['th_main'])

    df = pd.read_sql_query("SELECT * FROM fo31_equipements_critiques", conn)
    r = 5
    tot_cout = 0.0
    if df.empty:
        for _ in range(5):
            ws.set_row(r, 22)
            for col in range(9):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df.iterrows():
            ws.set_row(r, 24)
            tot_cout += float(row['cout_mad'] or 0)
            ws.write(r, 0, row['categorie'], styles['td_center'])
            ws.write(r, 1, row['identifiant'], styles['td_text'])
            ws.write(r, 2, row['modele_ref'], styles['td_text'])
            ws.write(r, 3, row['num_serie_licence'], styles['td_center'])
            ws.write(r, 4, row['affectation'], styles['td_text'])
            ws.write(r, 5, row['etat'], styles['td_center'])
            ws.write(r, 6, str(row['date_mise_en_service']), styles['td_center'])
            ws.write(r, 7, str(row['prochaine_echeance']), styles['td_center'])
            ws.write(r, 8, f"{row['fournisseur']} — {row['observations']}", styles['td_text'])
            r += 1

    ws.set_row(r, 24)
    ws.merge_range(r, 0, r, 6, f"Nombre d'équipements critiques suivis : {len(df)} | Valeur cumulée (MAD) :", styles['footer_label'])
    ws.write(r, 7, tot_cout, styles['footer_val'])
    ws.write(r, 8, "", styles['footer_label'])
    write_visa_footer(ws, styles, r + 2, 9)


def build_sheet_fo32(workbook, styles):
    ws = workbook.add_worksheet("DPM_FO_32_02_Reception")
    draw_official_header(ws, styles, "DPM_FO_32_02", "Fiche de Contrôle à la Réception et Évaluation Fournisseur", 12)
    for i, w in enumerate([16, 15, 18, 12, 16, 11, 11, 11, 11, 18, 14, 24]):
        ws.set_column(i, i, w)

    ws.set_row(4, 28)
    headers = [
        "Fournisseur", "N° DA / BC", "N° BL / Facture", "Date Réception", "Classe DPM_PR_02",
        "Qté BC/BL", "Specs CL_06", "Certificats", "Saisie ERP",
        "Décision Réception", "Éval. Fournisseur", "Observations / Réserves"
    ]
    for c_i, h in enumerate(headers):
        ws.write(4, c_i, h, styles['th_main'])

    df = pd.read_sql_query("SELECT * FROM fo32_controle_reception", conn)
    r = 5
    if df.empty:
        for _ in range(5):
            ws.set_row(r, 22)
            for col in range(12):
                ws.write(r, col, "", styles['td_text'])
            r += 1
    else:
        for _, row in df.iterrows():
            ws.set_row(r, 26)
            ws.write(r, 0, row['fournisseur'], styles['td_text'])
            ws.write(r, 1, row['num_da_bc'], styles['td_center'])
            ws.write(r, 2, row['num_bl_facture'], styles['td_center'])
            ws.write(r, 3, str(row['date_reception']), styles['td_center'])
            ws.write(r, 4, row['classe_pr02'], styles['td_center'])
            ws.write(r, 5, row['ctrl_quantites'], styles['td_center'])
            ws.write(r, 6, row['ctrl_specs_cl06'], styles['td_center'])
            ws.write(r, 7, row['ctrl_certificats'], styles['td_center'])
            ws.write(r, 8, row['ctrl_saisie_erp'], styles['td_center'])
            ws.write(r, 9, row['decision_reception'], styles['td_center'])
            ws.write(r, 10, row['eval_fournisseur'], styles['td_center'])
            ws.write(r, 11, row['observations'], styles['td_text'])
            r += 1

    write_visa_footer(ws, styles, r + 2, 12)


def build_sheets_cl06_07(workbook, styles):
    df = pd.read_sql_query("SELECT * FROM cl06_07_checklists", conn)

    ws6 = workbook.add_worksheet("DPM_CL_06_02_Achats")
    draw_official_header(ws6, styles, "DPM_CL_06_02", "Checklist des Spécifications d'Achat — Équipements Critiques", 3)
    ws6.set_column(0, 0, 28)
    ws6.set_column(1, 1, 68)
    ws6.set_column(2, 2, 26)
    ws6.set_row(4, 24)
    ws6.write(4, 0, "Équipement critique", styles['th_main'])
    ws6.write(4, 1, "Principales Spécifications Techniques et Réglementaires d'Achat", styles['th_main'])
    ws6.write(4, 2, "Observations", styles['th_main'])
    r = 5
    for _, row in df.iterrows():
        ws6.set_row(r, 40)
        ws6.write(r, 0, row['equipement_rubrique'], styles['td_text'])
        ws6.write(r, 1, row['specifications_achat'], styles['td_text'])
        ws6.write(r, 2, row['observations'], styles['td_text'])
        r += 1
    write_visa_footer(ws6, styles, r + 2, 3)

    ws7 = workbook.add_worksheet("DPM_CL_07_02_Maintenance")
    draw_official_header(ws7, styles, "DPM_CL_07_02", "Checklist des Recommandations d'Utilisation et de Maintenance", 3)
    ws7.set_column(0, 0, 28)
    ws7.set_column(1, 1, 48)
    ws7.set_column(2, 2, 48)
    ws7.set_row(4, 24)
    ws7.write(4, 0, "Équipement critique", styles['th_main'])
    ws7.write(4, 1, "Recommandations d'Utilisation", styles['th_main'])
    ws7.write(4, 2, "Recommandations de Maintenance", styles['th_main'])
    r = 5
    for _, row in df.iterrows():
        ws7.set_row(r, 40)
        ws7.write(r, 0, row['equipement_rubrique'], styles['td_text'])
        ws7.write(r, 1, row['recommandations_utilisation'], styles['td_text'])
        ws7.write(r, 2, row['recommandations_maintenance'], styles['td_text'])
        r += 1
    write_visa_footer(ws7, styles, r + 2, 3)


def generate_official_excel_pack(target_form="ALL"):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        wb = writer.book
        styles = get_official_styles(wb)
        df_all_eq = pd.read_sql_query("SELECT * FROM fo24_25_equipements", conn)

        if target_form in ["ALL", "FO_23"]:
            build_sheet_fo23(wb, styles)
        if target_form in ["ALL", "FO_24"]:
            df_fo24 = df_all_eq[df_all_eq['classe'] == "Équipements d'Ameublement (DPM_FO_24_02)"]
            build_sheet_fo24_or_25(wb, styles, "DPM_FO_24_02_Ameublement", "DPM_FO_24_02", "Registre des Équipements d'Ameublement de La DPM", df_fo24)
        if target_form in ["ALL", "FO_25"]:
            df_fo25 = df_all_eq[df_all_eq['classe'] == "Équipements de la Vigie (DPM_FO_25_02)"]
            build_sheet_fo24_or_25(wb, styles, "DPM_FO_25_02_Vigie", "DPM_FO_25_02", "Registre des Équipements de la Vigie du Pilotage", df_fo25)
        if target_form in ["ALL", "FO_24_25_ALL"]:
            build_sheet_fo24_or_25(wb, styles, "DPM_Equipements_Consolide", "DPM_PR_02_02", "Registre Consolidé des Équipements (FO_24 / FO_25)", df_all_eq)
        if target_form in ["ALL", "FO_26"]:
            build_sheet_fo26(wb, styles)
        if target_form in ["ALL", "FO_27"]:
            build_sheet_fo27(wb, styles)
        if target_form in ["ALL", "FO_28"]:
            build_sheet_fo28(wb, styles)
        if target_form in ["ALL", "FO_29"]:
            build_sheet_fo29(wb, styles)
        if target_form in ["ALL", "FO_30"]:
            build_sheet_fo30(wb, styles)
        if target_form in ["ALL", "FO_31"]:
            build_sheet_fo31(wb, styles)
        if target_form in ["ALL", "FO_32"]:
            build_sheet_fo32(wb, styles)
        if target_form in ["ALL", "CL_06_07"]:
            build_sheets_cl06_07(wb, styles)

    return output.getvalue()


# ==============================================================================
# 5. BARRE LATÉRALE DE NAVIGATION (VERSION 02)
# ==============================================================================
logo_b64 = get_logo_base64()
st.sidebar.markdown(
    f'<div style="background:white; padding:12px; border-radius:10px; text-align:center; margin-bottom:12px; border:1px solid #cbd5e1;">'
    f'<img src="data:image/png;base64,{logo_b64}" style="max-height:66px;">'
    f'</div>',
    unsafe_allow_html=True
)
st.sidebar.markdown(
    f"<div style='background:#f8fafc; color:#0f2c59; padding:10px 12px; border-radius:8px; font-size:0.80rem; margin-bottom:12px; border:1px solid #cbd5e1; border-left:4px solid #0f2c59;'>"
    f"<b>{RESPONSABLE_TITRE} :</b><br>{RESPONSABLE_NOM}<br>"
    f"<span style='color:#475569; font-size:0.74rem;'>PMJ : {PMJ_NOM}</span><br>"
    f"<span style='color:#25638a; font-size:0.74rem; font-weight:700;'>SM ISPO • Version {VERSION_DOC}</span>"
    f"</div>",
    unsafe_allow_html=True
)

menu = st.sidebar.radio(
    "Référentiel Officiel La DPM (v02)",
    [
        "📊 Tableau de Bord SM ISPO (DPM_FI_02_02)",
        "📡 Équipements Critiques : VHF/PPU/Simu (FO_31)",
        "🧾 Contrôle Réception & Fournisseurs (FO_32)",
        "🏗️ Infrastructures (DPM_FO_23_02)",
        "🖥️ Ameublement & Vigie (FO_24 / FO_25)",
        "📦 Consommables & Pharmacie (FO_26 / FO_27)",
        "🚤 Pilotines : Conso & Dispo (DPM_FO_28_02)",
        "🦺 Registre des EPIs (DPM_FO_29_02)",
        "✅ Checklists Achats & Maint. (CL_06 / CL_07)",
        "💰 Préparation du Budget (DPM_FO_30_02)"
    ]
)

st.sidebar.markdown("---")
st.sidebar.download_button(
    label="📘 Télécharger Cartable Complet v02 (.xlsx)",
    data=generate_official_excel_pack("ALL"),
    file_name=f"Cartable_Officiel_DPM_NWM_v02_{date.today()}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
    key="btn_dl_all_sidebar"
)

with st.sidebar.expander("🖼️ Logo & Sauvegarde Base SQL"):
    up_logo = st.file_uploader("Importer votre logo officiel (.png)", type=["png", "jpg", "jpeg"])
    if up_logo is not None:
        with open(LOGO_FILE, "wb") as f:
            f.write(up_logo.getbuffer())
        st.success("Logo officiel enregistré !")
        st.rerun()

    if os.path.exists(DB_FILE):
        with open(DB_FILE, "rb") as f:
            st.download_button(
                "⬇️ Sauvegarder la base (.db)",
                data=f,
                file_name=f"backup_dpm_nwm_v02_{date.today()}.db",
                use_container_width=True,
                key="btn_backup_db"
            )
    uploaded_db = st.file_uploader("Restaurer un fichier .db", type=["db", "sqlite"])
    if uploaded_db is not None:
        if st.button("⚠️ Confirmer la restauration", use_container_width=True):
            with open(DB_FILE, "wb") as f:
                f.write(uploaded_db.getbuffer())
            st.success("Base restaurée et migrée vers v02 avec succès !")
            st.rerun()

# ==============================================================================
# EN-TÊTE PRINCIPAL OFFICIEL NADOR WEST MED — LA DPM (MARINE OFFICIEL NWM)
# ==============================================================================
st.markdown(f"""
<div class="nwm-header">
    <div class="nwm-header-left">
        <div class="nwm-logo-wrapper">
            <img src="data:image/png;base64,{logo_b64}" style="height: 54px;">
        </div>
        <div>
            <div class="nwm-eyebrow">NADOR WEST MED  ·  LA DPM  ·  SM ISPO</div>
            <h1>Gestion des Ressources Matérielles (ERP erp-dpm-nwm)</h1>
            <p>Procédure DPM_PR_02_02 • Fiche Processus DPM_FI_02_02 • {RESPONSABLE_TITRE}</p>
        </div>
    </div>
    <div class="nwm-ref-box">
        <strong>Référentiel Documentaire v{VERSION_DOC}</strong><br>
        Formulaires DPM_FO_23_02 à DPM_FO_32_02<br>
        Checklists CL_06_02 / CL_07_02 • {DATE_EMISSION}
    </div>
</div>
""", unsafe_allow_html=True)

# ==============================================================================
# MODULE 1 : TABLEAU DE BORD SM ISPO (DPM_FI_02_02 — 4 KPIs OFFICIELS)
# ==============================================================================
if menu == "📊 Tableau de Bord SM ISPO (DPM_FI_02_02)":
    df_infra = pd.read_sql_query("SELECT * FROM fo23_infrastructures", conn)
    df_equip = pd.read_sql_query("SELECT * FROM fo24_25_equipements", conn)
    df_conso = pd.read_sql_query("SELECT * FROM fo26_27_consommables", conn)
    df_pil = pd.read_sql_query("SELECT * FROM fo28_pilotine", conn)
    df_epi = pd.read_sql_query("SELECT * FROM fo29_epis", conn)
    df_crit = pd.read_sql_query("SELECT * FROM fo31_equipements_critiques", conn)
    df_rec = pd.read_sql_query("SELECT * FROM fo32_controle_reception", conn)
    df_bud = pd.read_sql_query("SELECT * FROM fo30_budget_lignes", conn)
    df_cl = pd.read_sql_query("SELECT * FROM cl06_07_checklists", conn)

    aujourd_hui = pd.Timestamp(date.today())
    limite_30j = aujourd_hui + pd.Timedelta(days=30)

    # KPI 1 : Indisponibilité / Inadéquation des ressources critiques (Cible : 0)
    nb_indispo_crit = len(df_crit[df_crit['etat'].isin(['À réparer', 'Hors service'])]) if not df_crit.empty else 0
    nb_indispo_equip = len(df_equip[df_equip['util_etat'].isin(['À réparer', 'Hors service'])]) if not df_equip.empty else 0
    nb_indispo_epi = len(df_epi[df_epi['util_etat'] == 'À remplacer']) if not df_epi.empty else 0
    nb_indispo_infra = len(df_infra[df_infra['criticite'] == 'Critique - Urgent']) if not df_infra.empty else 0
    kpi1_indispo = nb_indispo_crit + nb_indispo_equip + nb_indispo_epi + nb_indispo_infra

    # KPI 2 : Conformité des échéances réglementaires EPI / VHF / PPU (Cible : 100 %)
    total_suivis_ech = 0
    conformes_ech = 0
    alertes_crit_df = pd.DataFrame()
    if not df_crit.empty:
        df_crit['ech_dt'] = pd.to_datetime(df_crit['prochaine_echeance'], errors='coerce')
        valid_crit = df_crit[df_crit['ech_dt'].notna()]
        total_suivis_ech += len(valid_crit)
        conformes_ech += len(valid_crit[valid_crit['ech_dt'] >= aujourd_hui])
        alertes_crit_df = valid_crit[valid_crit['ech_dt'] <= limite_30j]

    alertes_epi_df = pd.DataFrame()
    if not df_epi.empty:
        df_epi['ech_dt'] = pd.to_datetime(df_epi['util_echeance'], errors='coerce')
        valid_epi = df_epi[df_epi['ech_dt'].notna()]
        total_suivis_ech += len(valid_epi)
        conformes_ech += len(valid_epi[valid_epi['ech_dt'] >= aujourd_hui])
        alertes_epi_df = valid_epi[valid_epi['ech_dt'] <= limite_30j]

    alertes_pharma_df = pd.DataFrame()
    df_pharma = df_conso[df_conso['categorie'] == 'Pharmacie (FO_27)'].copy() if not df_conso.empty else pd.DataFrame()
    if not df_pharma.empty:
        df_pharma['fin_date_expir_dt'] = pd.to_datetime(df_pharma['fin_date_expir'], errors='coerce')
        alertes_pharma_df = df_pharma[df_pharma['fin_date_expir_dt'] <= limite_30j]

    kpi2_conformite = (conformes_ech / total_suivis_ech * 100.0) if total_suivis_ech > 0 else 100.0

    # KPI 3 : Disponibilité opérationnelle des pilotines (Cible : >= 96 %, franchise <= 15 j/an)
    tot_jours_indispo = float(df_pil['jours_indispo'].fillna(0).sum()) if not df_pil.empty else 0.0
    kpi3_dispo_pil = max(0.0, ((365.0 - tot_jours_indispo) / 365.0) * 100.0)

    # KPI 4 : Taux d'exécution budgétaire (Cible : 90 % - 100 %)
    tot_budget_alloue = float(df_bud['cout_estime_n'].fillna(0).sum()) if not df_bud.empty else 0.0
    tot_budget_engage = float(df_bud['cout_engage'].fillna(0).sum()) if not df_bud.empty else 0.0
    kpi4_exec_bud = (tot_budget_engage / tot_budget_alloue * 100.0) if tot_budget_alloue > 0 else 0.0

    # Affichage des 4 KPIs Officiels SM ISPO (DPM_FI_02_02)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        cls_1 = "danger" if kpi1_indispo > 0 else "success"
        st.markdown(f"""
        <div class="metric-card {cls_1}">
            <div class="metric-label">KPI 1 • Indisponibilités Critiques</div>
            <div class="metric-value">{kpi1_indispo} incident(s)</div>
            <div class="metric-sub">Cible SM ISPO : 0 (FO_31, FO_29, FO_23/25)</div>
        </div>""", unsafe_allow_html=True)

    with c2:
        cls_2 = "success" if kpi2_conformite >= 100.0 else "danger"
        st.markdown(f"""
        <div class="metric-card {cls_2}">
            <div class="metric-label">KPI 2 • Conformité Échéances</div>
            <div class="metric-value">{kpi2_conformite:.1f} %</div>
            <div class="metric-sub">Cible : 100 % ({conformes_ech}/{total_suivis_ech} à jour EPI/VHF/PPU)</div>
        </div>""", unsafe_allow_html=True)

    with c3:
        if tot_jours_indispo > 15:
            cls_3 = "danger"
        elif tot_jours_indispo >= 10 or kpi3_dispo_pil < 96.0:
            cls_3 = "warning"
        else:
            cls_3 = "success"
        st.markdown(f"""
        <div class="metric-card {cls_3}">
            <div class="metric-label">KPI 3 • Disponibilité Pilotines</div>
            <div class="metric-value">{kpi3_dispo_pil:.1f} %</div>
            <div class="metric-sub">Cible : ≥ 96 % • Indispo : {tot_jours_indispo:.1f} / 15 j/an</div>
        </div>""", unsafe_allow_html=True)

    with c4:
        cls_4 = "success" if 90.0 <= kpi4_exec_bud <= 100.0 else "maritime"
        st.markdown(f"""
        <div class="metric-card {cls_4}">
            <div class="metric-label">KPI 4 • Exécution Budgétaire</div>
            <div class="metric-value">{kpi4_exec_bud:.1f} %</div>
            <div class="metric-sub">Cible : 90–100 % ({tot_budget_engage:,.0f} / {tot_budget_alloue:,.0f} MAD)</div>
        </div>""", unsafe_allow_html=True)

    # Alertes réglementaires et contractuelles
    nb_alertes_30j = len(alertes_crit_df) + len(alertes_epi_df) + len(alertes_pharma_df)
    if kpi1_indispo == 0 and nb_alertes_30j == 0 and tot_jours_indispo < 10:
        st.success("✅ **Conformité SM ISPO (`DPM_FI_02_02`) :** Aucune indisponibilité critique, aucune échéance à moins de 30 jours et franchise pilotines maîtrisée.")
    else:
        if kpi1_indispo > 0:
            st.error(f"🚨 **Alerte KPI 1 (`DPM_FI_02_02`) :** {kpi1_indispo} équipement(s) critique(s) ou infrastructure(s) signalé(s) à réparer / remplacer.")
        if tot_jours_indispo > 15:
            st.error(f"🚨 **Franchise Pilotines dépassée (`DPM_FO_28_02` — Annexe A6) :** {tot_jours_indispo:.1f} j cumulés (> 15 j/an) — Appliquer l'arrêt de facturation contractuel.")
        elif tot_jours_indispo >= 10:
            st.warning(f"⚠️ **Seuil d'alerte Pilotines (`DPM_FO_28_02`) :** {tot_jours_indispo:.1f} / 15 j d'indisponibilité cumulés.")
        if not alertes_crit_df.empty:
            st.warning(f"⚠️ **Échéance Équipements Critiques (`DPM_FO_31_02`) :** {len(alertes_crit_df)} équipement(s) à échéance dans moins de 30 jours.")
            st.dataframe(alertes_crit_df[['id', 'categorie', 'identifiant', 'num_serie_licence', 'prochaine_echeance']], use_container_width=True, hide_index=True)
        if not alertes_epi_df.empty:
            st.warning(f"⚠️ **Échéance Servicing EPI (`DPM_FO_29_02`) :** {len(alertes_epi_df)} EPI(s) à échéance dans moins de 30 jours.")
            st.dataframe(alertes_epi_df[['id', 'article', 'affectation_pilote', 'util_echeance', 'observations']], use_container_width=True, hide_index=True)
        if not alertes_pharma_df.empty:
            st.warning(f"⚠️ **Péremption Pharmacie (`DPM_FO_27_02`) :** {len(alertes_pharma_df)} article(s) pharmaceutique(s) arrivent à expiration.")
            st.dataframe(alertes_pharma_df[['id', 'article', 'fin_qte', 'fin_date_expir', 'observations']], use_container_width=True, hide_index=True)

    # Graphiques simples et lisibles
    st.markdown("---")
    g1, g2 = st.columns(2)

    with g1:
        st.markdown("##### 📡 Parc Équipements Critiques par Catégorie (`DPM_FO_31_02`)")
        if not df_crit.empty:
            df_cat = df_crit.groupby('categorie', as_index=False)['cout_mad'].sum().sort_values('cout_mad', ascending=True)
            fig_val = px.bar(
                df_cat,
                x='cout_mad',
                y='categorie',
                orientation='h',
                text_auto=',.0f',
                labels={'cout_mad': 'Valeur (MAD)', 'categorie': ''},
                color_discrete_sequence=['#0F2C59']
            )
            fig_val.update_traces(textposition='outside', cliponaxis=False)
            fig_val.update_layout(
                height=310,
                margin=dict(t=10, b=20, l=10, r=45),
                plot_bgcolor='white',
                paper_bgcolor='white',
                xaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
                yaxis=dict(showgrid=False)
            )
            st.plotly_chart(fig_val, use_container_width=True)
        else:
            st.info("Aucun équipement critique enregistré dans `DPM_FO_31_02`.")

    with g2:
        st.markdown("##### 🚤 Suivi de la Consommation des Pilotines (`DPM_FO_28_02`)")
        if not df_pil.empty:
            df_pil_plot = df_pil.copy()
            df_pil_plot['Gasoil Consommé (L)'] = df_pil_plot['debut_gasoil'] + df_pil_plot['livre_gasoil'] - df_pil_plot['fin_gasoil']
            df_pil_plot['Lubrifiant Consommé (L)'] = df_pil_plot['debut_lubrif'] + df_pil_plot['livre_lubrif'] - df_pil_plot['fin_lubrif']
            fig_pil = px.bar(
                df_pil_plot,
                x='fin_date',
                y=['Gasoil Consommé (L)', 'Lubrifiant Consommé (L)'],
                barmode='group',
                text_auto='.1f',
                labels={'fin_date': 'Période', 'value': 'Litres consommés', 'variable': 'Fluide'},
                color_discrete_sequence=['#0F2C59', '#25638A']
            )
            fig_pil.update_traces(textposition='outside', cliponaxis=False)
            fig_pil.update_layout(
                height=310,
                margin=dict(t=10, b=20, l=10, r=10),
                plot_bgcolor='white',
                paper_bgcolor='white',
                yaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=None)
            )
            st.plotly_chart(fig_pil, use_container_width=True)
        else:
            st.info("Aucun relevé saisi dans `DPM_FO_28_02`. Le graphique s'affichera automatiquement dès le premier relevé.")

    # Synthèse de l'ensemble du cartable documentaire Version 02
    st.markdown("---")
    st.markdown("##### 📋 État des Registres & Formulaires Officiels SM ISPO — Version 02")
    recap_df = pd.DataFrame([
        {"Code v02": "DPM_FO_23_02", "Registre Officiel": "Registre des Infrastructures de La DPM", "Lignes": len(df_infra)},
        {"Code v02": "DPM_FO_24_02 / 25_02", "Registre Officiel": "Équipements d'Ameublement & Vigie du Pilotage", "Lignes": len(df_equip)},
        {"Code v02": "DPM_FO_26_02 / 27_02", "Registre Officiel": "États des Consommations Générales & Pharmaceutiques", "Lignes": len(df_conso)},
        {"Code v02": "DPM_FO_28_02", "Registre Officiel": "Registre de Consommation et Disponibilité des Pilotines", "Lignes": len(df_pil)},
        {"Code v02": "DPM_FO_29_02", "Registre Officiel": "Registre des Équipements de Protection Individuelle (EPIs)", "Lignes": len(df_epi)},
        {"Code v02": "DPM_FO_30_02", "Registre Officiel": "Formulaire de Préparation du Budget de La DPM", "Lignes": len(df_bud)},
        {"Code v02": "DPM_FO_31_02", "Registre Officiel": "Registre des Équipements Critiques (VHF ATEX, PPU, Simulateur)", "Lignes": len(df_crit)},
        {"Code v02": "DPM_FO_32_02", "Registre Officiel": "Fiche de Contrôle à la Réception et Évaluation Fournisseur", "Lignes": len(df_rec)},
        {"Code v02": "DPM_CL_06_02 / 07_02", "Registre Officiel": "Checklists Spécifications d'Achat & Maintenance", "Lignes": len(df_cl)},
    ])
    st.dataframe(recap_df, use_container_width=True, hide_index=True)

# ==============================================================================
# MODULE 2 (NOUVEAU v02) : ÉQUIPEMENTS CRITIQUES (DPM_FO_31_02)
# ==============================================================================
elif menu == "📡 Équipements Critiques : VHF/PPU/Simu (FO_31)":
    st.markdown(f'<div class="section-title"><h3>📡 DPM_FO_31_02 — Registre des Équipements Critiques (VHF ATEX, PPU, Simulateur)</h3><span class="section-badge">Version {VERSION_DOC} • {DATE_EMISSION}</span></div>', unsafe_allow_html=True)
    cats_crit = ["VHF ATEX", "PPU & Logiciels ENC", "Simulateur de pilotage", "Autre équipement critique"]
    etats_crit = ["Opérationnel", "En maintenance", "À réparer", "Hors service"]

    tab1, tab2, tab3 = st.tabs(["📋 Registre & Export Officiel FO_31", "➕ Nouvel Équipement Critique", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        df_crit = pd.read_sql_query("SELECT * FROM fo31_equipements_critiques", conn)
        f1, f2 = st.columns([2, 1])
        filtre_cat = f1.multiselect("Filtrer par Catégorie", options=cats_crit, default=cats_crit)
        search_q = f2.text_input("🔍 Rechercher (N° série, licence, modèle...)", "")

        df_f = df_crit[df_crit['categorie'].isin(filtre_cat)] if not df_crit.empty else df_crit
        if search_q.strip() and not df_f.empty:
            mask = df_f.astype(str).apply(lambda x: x.str.contains(search_q, case=False, na=False)).any(axis=1)
            df_f = df_f[mask]

        edited_crit = st.data_editor(df_f, use_container_width=True, disabled=["id"], num_rows="fixed", key="ed_fo31")
        c_b1, c_b2 = st.columns([1, 2])
        if c_b1.button("💾 Sauvegarder l'édition rapide (FO_31)", key="save_fast_fo31"):
            for _, r in edited_crit.iterrows():
                c.execute('''UPDATE fo31_equipements_critiques SET
                    categorie=?, identifiant=?, modele_ref=?, num_serie_licence=?,
                    affectation=?, etat=?, date_mise_en_service=?, prochaine_echeance=?,
                    cout_mad=?, fournisseur=?, observations=? WHERE id=?''', (
                    r['categorie'], r['identifiant'], r['modele_ref'], r['num_serie_licence'],
                    r['affectation'], r['etat'], str(r['date_mise_en_service']), str(r['prochaine_echeance']),
                    float(r['cout_mad'] or 0), r['fournisseur'], r['observations'], int(r['id'])
                ))
            conn.commit()
            st.success("Registre DPM_FO_31_02 mis à jour !")
            st.rerun()

        c_b2.download_button(
            "📥 Exporter DPM_FO_31_02 Officiel (.xlsx)",
            data=generate_official_excel_pack("FO_31"),
            file_name=f"DPM_FO_31_02_Equipements_Critiques_{date.today()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_fo31"
        )

    with tab2:
        with st.form("add_fo31"):
            c1, c2, c3 = st.columns(3)
            with c1:
                cat = st.selectbox("Catégorie", cats_crit)
                ident = st.text_input("Identifiant (ex. VHF ATEX #11, PPU #01)")
                mod = st.text_input("Modèle / Référence")
                sn = st.text_input("N° de Série / Clé Licence")
            with c2:
                aff = st.text_input("Affectation", value="Station / Pilotes")
                etat = st.selectbox("État", etats_crit)
                dt_mes = st.date_input("Date de mise en service", date.today())
                dt_ech = st.date_input("Prochaine échéance (Maint. / Lic.)", date.today() + timedelta(days=365))
            with c3:
                cout = st.number_input("Coût (MAD)", min_value=0.0, step=500.0)
                fourn = st.text_input("Fournisseur")
                obs = st.text_area("Observations (BC / BL / Facture / Contrat)")
            if st.form_submit_button("➕ Enregistrer dans DPM_FO_31_02"):
                c.execute('''INSERT INTO fo31_equipements_critiques (
                    categorie, identifiant, modele_ref, num_serie_licence,
                    affectation, etat, date_mise_en_service, prochaine_echeance,
                    cout_mad, fournisseur, observations
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?)''', (
                    cat, ident, mod, sn, aff, etat, str(dt_mes), str(dt_ech), cout, fourn, obs
                ))
                conn.commit()
                st.success("Équipement critique enregistré !")
                st.rerun()

    with tab3:
        df_crit = pd.read_sql_query("SELECT * FROM fo31_equipements_critiques", conn)
        if not df_crit.empty:
            id_sel = st.selectbox(
                "Sélectionner la ligne à modifier ou supprimer",
                df_crit['id'].tolist(),
                format_func=lambda x: f"ID #{x} — [{df_crit[df_crit['id']==x]['categorie'].values[0]}] {df_crit[df_crit['id']==x]['identifiant'].values[0]} ({df_crit[df_crit['id']==x]['num_serie_licence'].values[0]})"
            )
            row = df_crit[df_crit['id'] == id_sel].iloc[0]
            with st.form("edit_fo31"):
                c1, c2, c3 = st.columns(3)
                with c1:
                    u_cat = st.selectbox("Catégorie", cats_crit, index=cats_crit.index(row['categorie']) if row['categorie'] in cats_crit else 0)
                    u_id = st.text_input("Identifiant", value=str(row['identifiant']))
                    u_mod = st.text_input("Modèle / Référence", value=str(row['modele_ref']))
                    u_sn = st.text_input("N° Série / Licence", value=str(row['num_serie_licence']))
                with c2:
                    u_aff = st.text_input("Affectation", value=str(row['affectation']))
                    u_etat = st.selectbox("État", etats_crit, index=etats_crit.index(row['etat']) if row['etat'] in etats_crit else 0)
                    u_mes = st.date_input("Mise en service", value=parse_date_safe(row['date_mise_en_service']))
                    u_ech = st.date_input("Prochaine échéance", value=parse_date_safe(row['prochaine_echeance']))
                with c3:
                    u_cout = st.number_input("Coût (MAD)", min_value=0.0, value=float(row['cout_mad'] or 0))
                    u_fourn = st.text_input("Fournisseur", value=str(row['fournisseur']))
                    u_obs = st.text_area("Observations", value=str(row['observations']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    c.execute('''UPDATE fo31_equipements_critiques SET
                        categorie=?, identifiant=?, modele_ref=?, num_serie_licence=?,
                        affectation=?, etat=?, date_mise_en_service=?, prochaine_echeance=?,
                        cout_mad=?, fournisseur=?, observations=? WHERE id=?''', (
                        u_cat, u_id, u_mod, u_sn, u_aff, u_etat, str(u_mes), str(u_ech),
                        u_cout, u_fourn, u_obs, id_sel
                    ))
                    conn.commit()
                    st.success("Mis à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM fo31_equipements_critiques WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("Supprimé.")
                    st.rerun()
        else:
            st.info("Aucun équipement critique enregistré.")

# ==============================================================================
# MODULE 3 (NOUVEAU v02) : CONTRÔLE RÉCEPTION & FOURNISSEURS (DPM_FO_32_02)
# ==============================================================================
elif menu == "🧾 Contrôle Réception & Fournisseurs (FO_32)":
    st.markdown(f'<div class="section-title"><h3>🧾 DPM_FO_32_02 — Fiche de Contrôle à la Réception et Évaluation Fournisseur</h3><span class="section-badge">Section D • DPM_PR_02_02</span></div>', unsafe_allow_html=True)
    classes_rec = ["VHF / PPU / Simulateur", "EPIs & Workwear", "Vigie", "Ameublement", "Consommables / Pharmacie", "Pilotines / Autre"]
    conf_opts = ["Conforme", "Non conforme", "N/A"]
    dec_opts = ["Acceptée sans réserve", "Acceptée avec réserves", "Refusée (retour fournisseur)"]
    eval_opts = ["Satisfaisant", "Moyen", "Insatisfaisant"]

    tab1, tab2, tab3 = st.tabs(["📋 Historique & Export Officiel FO_32", "➕ Nouveau Contrôle Réception", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        df_rec = pd.read_sql_query("SELECT * FROM fo32_controle_reception", conn)
        if not df_rec.empty:
            st.dataframe(df_rec, use_container_width=True, hide_index=True)
        else:
            st.info("Aucun contrôle à la réception enregistré.")
        st.download_button(
            "📥 Exporter DPM_FO_32_02 Officiel (.xlsx)",
            data=generate_official_excel_pack("FO_32"),
            file_name=f"DPM_FO_32_02_Controle_Reception_{date.today()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_fo32"
        )

    with tab2:
        with st.form("add_fo32"):
            st.markdown("##### 1. Identification de la livraison")
            c1, c2, c3 = st.columns(3)
            with c1:
                fourn = st.text_input("Fournisseur / Prestataire")
                da_bc = st.text_input("N° DA / N° Bon de Commande (BC)")
            with c2:
                bl_fac = st.text_input("N° Bon de Livraison (BL) / N° Facture")
                dt_rec = st.date_input("Date de réception", date.today())
            with c3:
                lieu = st.text_input("Lieu de livraison", value="Station de Pilotage — Nador West Med")
                cl_pr = st.selectbox("Classe DPM_PR_02 concernée", classes_rec)

            st.markdown("##### 2. Points de contrôle qualité et conformité (6 critères)")
            q1, q2, q3 = st.columns(3)
            with q1:
                c_qte = st.selectbox("Quantités conformes au BC/BL", conf_opts)
                c_spec = st.selectbox("Spécifications conformes à DPM_CL_06_02", conf_opts)
            with q2:
                c_cert = st.selectbox("Certificats réglementaires joints (ATEX/SOLAS/CE)", conf_opts)
                c_ser = st.selectbox("Relevé N° série / péremption effectué", conf_opts)
            with q3:
                c_emb = st.selectbox("État physique, emballage & notices complets", conf_opts)
                c_erp = st.selectbox("Saisie effectuée dans l'ERP (erp-dpm-nwm)", conf_opts)

            st.markdown("##### 3. Décision et évaluation fournisseur")
            d1, d2 = st.columns(2)
            with d1:
                dec = st.selectbox("Décision de réception", dec_opts)
            with d2:
                ev = st.selectbox("Évaluation fournisseur (Délai / Qualité / Réactivité)", eval_opts)
            obs = st.text_area("Observations / Réserves éventuelles")

            if st.form_submit_button("➕ Enregistrer la fiche DPM_FO_32_02"):
                c.execute('''INSERT INTO fo32_controle_reception (
                    fournisseur, num_da_bc, num_bl_facture, date_reception, lieu_livraison, classe_pr02,
                    ctrl_quantites, ctrl_specs_cl06, ctrl_certificats, ctrl_series_exp,
                    ctrl_etat_emballage, ctrl_saisie_erp, decision_reception, eval_fournisseur, observations
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
                    fourn, da_bc, bl_fac, str(dt_rec), lieu, cl_pr,
                    c_qte, c_spec, c_cert, c_ser, c_emb, c_erp, dec, ev, obs
                ))
                conn.commit()
                st.success("Fiche de contrôle à la réception enregistrée !")
                st.rerun()

    with tab3:
        df_rec = pd.read_sql_query("SELECT * FROM fo32_controle_reception", conn)
        if not df_rec.empty:
            id_sel = st.selectbox(
                "Sélectionner la fiche à modifier ou supprimer",
                df_rec['id'].tolist(),
                format_func=lambda x: f"ID #{x} — {df_rec[df_rec['id']==x]['fournisseur'].values[0]} ({df_rec[df_rec['id']==x]['num_da_bc'].values[0]})"
            )
            row = df_rec[df_rec['id'] == id_sel].iloc[0]
            with st.form("edit_fo32"):
                c1, c2 = st.columns(2)
                with c1:
                    u_fourn = st.text_input("Fournisseur", value=str(row['fournisseur']))
                    u_bc = st.text_input("N° DA / BC", value=str(row['num_da_bc']))
                    u_bl = st.text_input("N° BL / Facture", value=str(row['num_bl_facture']))
                    u_dt = st.date_input("Date réception", value=parse_date_safe(row['date_reception']))
                with c2:
                    u_cl = st.selectbox("Classe DPM_PR_02", classes_rec, index=classes_rec.index(row['classe_pr02']) if row['classe_pr02'] in classes_rec else 0)
                    u_dec = st.selectbox("Décision", dec_opts, index=dec_opts.index(row['decision_reception']) if row['decision_reception'] in dec_opts else 0)
                    u_ev = st.selectbox("Évaluation fournisseur", eval_opts, index=eval_opts.index(row['eval_fournisseur']) if row['eval_fournisseur'] in eval_opts else 0)
                    u_obs = st.text_area("Observations", value=str(row['observations']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    c.execute('''UPDATE fo32_controle_reception SET
                        fournisseur=?, num_da_bc=?, num_bl_facture=?, date_reception=?,
                        classe_pr02=?, decision_reception=?, eval_fournisseur=?, observations=? WHERE id=?''', (
                        u_fourn, u_bc, u_bl, str(u_dt), u_cl, u_dec, u_ev, u_obs, id_sel
                    ))
                    conn.commit()
                    st.success("Fiche mise à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM fo32_controle_reception WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("Fiche supprimée.")
                    st.rerun()
        else:
            st.info("Aucune fiche à modifier.")

# ==============================================================================
# MODULE 4 : INFRASTRUCTURES PERMANENTES (DPM_FO_23_02)
# ==============================================================================
elif menu == "🏗️ Infrastructures (DPM_FO_23_02)":
    st.markdown(f'<div class="section-title"><h3>🏗️ DPM_FO_23_02 — Registre des Infrastructures de La DPM</h3><span class="section-badge">Version {VERSION_DOC} • {DATE_EMISSION}</span></div>', unsafe_allow_html=True)
    etats_gen = ["Bon", "Moyen", "Dégradé", "Hors service"]
    crit_list = ["Normal", "Moyen", "Critique - Urgent"]
    tab1, tab2, tab3 = st.tabs(["📋 Registre & Export Officiel", "➕ Nouvelle Infrastructure", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        df_infra = pd.read_sql_query("SELECT * FROM fo23_infrastructures", conn)
        edited_infra = st.data_editor(df_infra, use_container_width=True, disabled=["id"], num_rows="fixed", key="ed_fo23")
        c_btn1, c_btn2 = st.columns([1, 2])
        if c_btn1.button("💾 Sauvegarder l'édition rapide (FO_23)", key="save_fast_fo23"):
            for _, r in edited_infra.iterrows():
                c.execute('''UPDATE fo23_infrastructures SET
                    infrastructure=?, etat_general=?, besoins_reparation=?, reparations_commentaire=?,
                    reparations_cout=?, criticite=?, date_mise_a_jour=?, observations=? WHERE id=?''',
                    (r['infrastructure'], r.get('etat_general', 'Bon'), r['besoins_reparation'], r['reparations_commentaire'],
                     float(r['reparations_cout'] or 0), r['criticite'], str(r['date_mise_a_jour']), r['observations'], int(r['id'])))
            conn.commit()
            st.success("Tableau mis à jour avec succès !")
            st.rerun()
        c_btn2.download_button(
            "📥 Exporter DPM_FO_23_02 Officiel (.xlsx)",
            data=generate_official_excel_pack("FO_23"),
            file_name=f"DPM_FO_23_02_Infrastructures_{date.today()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_fo23"
        )

    with tab2:
        with st.form("add_fo23"):
            c1, c2 = st.columns(2)
            with c1:
                infra = st.text_input("Infrastructure / Local")
                etat_g = st.selectbox("État général", etats_gen)
                besoins = st.text_area("Besoins de réparation identifiés")
                criticite = st.selectbox("Criticité", crit_list)
            with c2:
                rep_comm = st.text_area("Réparations réalisées — Description")
                rep_cout = st.number_input("Coût (MAD)", min_value=0.0, step=100.0)
                dt_maj = st.date_input("Date", date.today())
                obs = st.text_input("Observations / Échéance")
            if st.form_submit_button("➕ Enregistrer dans DPM_FO_23_02"):
                c.execute('''INSERT INTO fo23_infrastructures (
                    infrastructure, etat_general, besoins_reparation, reparations_commentaire,
                    reparations_cout, criticite, date_mise_a_jour, observations
                ) VALUES (?,?,?,?,?,?,?,?)''', (infra, etat_g, besoins, rep_comm, rep_cout, criticite, str(dt_maj), obs))
                conn.commit()
                st.success("Infrastructure enregistrée !")
                st.rerun()

    with tab3:
        df_infra = pd.read_sql_query("SELECT * FROM fo23_infrastructures", conn)
        if not df_infra.empty:
            id_sel = st.selectbox("Sélectionner la ligne à modifier ou supprimer", df_infra['id'].tolist(), format_func=lambda x: f"ID #{x} — {df_infra[df_infra['id']==x]['infrastructure'].values[0]}")
            row = df_infra[df_infra['id'] == id_sel].iloc[0]
            with st.form("edit_fo23"):
                c1, c2 = st.columns(2)
                with c1:
                    u_infra = st.text_input("Infrastructure / Local", value=str(row['infrastructure']))
                    eg_val = str(row.get('etat_general', 'Bon') or 'Bon')
                    u_eg = st.selectbox("État général", etats_gen, index=etats_gen.index(eg_val) if eg_val in etats_gen else 0)
                    u_besoins = st.text_area("Besoins de réparation", value=str(row['besoins_reparation']))
                    u_crit = st.selectbox("Criticité", crit_list, index=crit_list.index(row['criticite']) if row['criticite'] in crit_list else 0)
                with c2:
                    u_comm = st.text_area("Réparations réalisées", value=str(row['reparations_commentaire']))
                    u_cout = st.number_input("Coût (MAD)", min_value=0.0, value=float(row['reparations_cout'] or 0))
                    u_dt = st.date_input("Date", value=parse_date_safe(row['date_mise_a_jour']))
                    u_obs = st.text_input("Observations", value=str(row['observations']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    c.execute('''UPDATE fo23_infrastructures SET
                        infrastructure=?, etat_general=?, besoins_reparation=?, reparations_commentaire=?,
                        reparations_cout=?, criticite=?, date_mise_a_jour=?, observations=? WHERE id=?''',
                        (u_infra, u_eg, u_besoins, u_comm, u_cout, u_crit, str(u_dt), u_obs, id_sel))
                    conn.commit()
                    st.success("Mis à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM fo23_infrastructures WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("Supprimé.")
                    st.rerun()
        else:
            st.info("Aucune infrastructure enregistrée.")

# ==============================================================================
# MODULE 5 : AMEUBLEMENT & VIGIE (DPM_FO_24_02 & DPM_FO_25_02)
# ==============================================================================
elif menu == "🖥️ Ameublement & Vigie (FO_24 / FO_25)":
    st.markdown(f'<div class="section-title"><h3>🖥️ DPM_FO_24_02 & DPM_FO_25_02 — Équipements d\'Ameublement, Vigie & Voitures de Service</h3><span class="section-badge">DPM_PR_02_02</span></div>', unsafe_allow_html=True)
    classes_pr02 = [
        "Équipements d'Ameublement (DPM_FO_24_02)",
        "Équipements de la Vigie (DPM_FO_25_02)",
        "Parc des Voitures de Service",
        "Autre équipement DPM"
    ]
    etats_list = ["Bon", "Moyen", "À réparer", "Hors service"]

    tab1, tab2, tab3 = st.tabs(["📋 Registre & Exports Officiels", "➕ Nouvel Équipement", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        df_eq = pd.read_sql_query("SELECT * FROM fo24_25_equipements", conn)
        f1, f2 = st.columns([2, 1])
        all_present = sorted(list(set(classes_pr02 + (df_eq['classe'].dropna().unique().tolist() if not df_eq.empty else []))))
        filtre_classe = f1.multiselect("Filtrer par Classe (`DPM_PR_02_02`)", options=all_present, default=all_present)
        search_q = f2.text_input("🔍 Rechercher (N° série, Article...)", "")

        df_filtered = df_eq[df_eq['classe'].isin(filtre_classe)] if not df_eq.empty else df_eq
        if search_q.strip() and not df_filtered.empty:
            mask = df_filtered.astype(str).apply(lambda x: x.str.contains(search_q, case=False, na=False)).any(axis=1)
            df_filtered = df_filtered[mask]

        edited_eq = st.data_editor(df_filtered, use_container_width=True, disabled=["id"], num_rows="fixed", key="ed_fo24_25")

        if st.button("💾 Sauvegarder l'édition rapide du tableau", key="save_fast_fo24"):
            for _, r in edited_eq.iterrows():
                c.execute('''UPDATE fo24_25_equipements SET
                    classe=?, article=?, reference_serie=?, cout_estime=?,
                    util_etat=?, util_quantite=?, util_emplacement=?,
                    stock_quantite=?, stock_localisation=?, qte_manquante=?,
                    besoin_achat=?, besoin_reparation=?,
                    date_reception=?, echeance_garantie=?, observations=? WHERE id=?''', (
                    r['classe'], r['article'], r['reference_serie'], float(r['cout_estime'] or 0),
                    r['util_etat'], int(r['util_quantite'] or 0), r['util_emplacement'],
                    int(r['stock_quantite'] or 0), r['stock_localisation'], int(r.get('qte_manquante', 0) or 0),
                    r['besoin_achat'], r['besoin_reparation'],
                    str(r['date_reception']), str(r['echeance_garantie']), r['observations'], int(r['id'])
                ))
            conn.commit()
            st.success("Modifications enregistrées !")
            st.rerun()

        st.markdown("##### 📥 Téléchargements Officiels Nador West Med (v02)")
        ex1, ex2, ex3 = st.columns(3)
        ex1.download_button("📥 Exporter DPM_FO_24_02 (Ameublement)", data=generate_official_excel_pack("FO_24"), file_name=f"DPM_FO_24_02_Ameublement_{date.today()}.xlsx", use_container_width=True, key="dl_fo24")
        ex2.download_button("📥 Exporter DPM_FO_25_02 (Vigie)", data=generate_official_excel_pack("FO_25"), file_name=f"DPM_FO_25_02_Vigie_{date.today()}.xlsx", use_container_width=True, key="dl_fo25")
        ex3.download_button("📥 Exporter Registre Consolidé", data=generate_official_excel_pack("FO_24_25_ALL"), file_name=f"DPM_Equipements_Consolide_{date.today()}.xlsx", use_container_width=True, key="dl_fo24_25_all")

    with tab2:
        with st.form("add_fo24_25"):
            c1, c2, c3 = st.columns(3)
            with c1:
                classe = st.selectbox("Classe (`DPM_PR_02_02`)", classes_pr02)
                article = st.text_input("Article / Désignation")
                ref_serie = st.text_input("Numéro de Série / Référence")
                cout_est = st.number_input("Coût Estimé (MAD)", min_value=0.0, step=100.0)
            with c2:
                u_etat = st.selectbox("État (En utilisation)", etats_list)
                u_qte = st.number_input("Qté existante (En utilisation)", min_value=0, value=1)
                u_emp = st.text_input("Emplacement", value="Station de Pilotage")
                s_qte = st.number_input("Qté en stock", min_value=0, value=0)
                s_loc = st.text_input("Localisation stock", value="Magasin DPM")
            with c3:
                q_manq = st.number_input("Qté manquante", min_value=0, value=0)
                b_achat = st.text_input("Besoin Achat", value="Non")
                b_repa = st.text_input("Besoin Réparation", value="Non")
                dt_rec = st.date_input("Date de Réception", date.today())
                dt_gar = st.date_input("Échéance Garantie", date.today() + timedelta(days=730))
                obs = st.text_area("Observations")

            if st.form_submit_button("➕ Enregistrer l'équipement"):
                c.execute('''INSERT INTO fo24_25_equipements (
                    classe, article, reference_serie, cout_estime,
                    util_etat, util_quantite, util_emplacement,
                    stock_quantite, stock_localisation, qte_manquante,
                    besoin_achat, besoin_reparation,
                    date_reception, echeance_garantie, observations
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
                    classe, article, ref_serie, cout_est,
                    u_etat, u_qte, u_emp, s_qte, s_loc, q_manq,
                    b_achat, b_repa, str(dt_rec), str(dt_gar), obs
                ))
                conn.commit()
                st.success("Équipement enregistré !")
                st.rerun()

    with tab3:
        df_eq = pd.read_sql_query("SELECT * FROM fo24_25_equipements", conn)
        if not df_eq.empty:
            id_sel = st.selectbox("Sélectionner l'équipement à modifier ou supprimer", df_eq['id'].tolist(), format_func=lambda x: f"ID #{x} — [{df_eq[df_eq['id']==x]['classe'].values[0]}] {df_eq[df_eq['id']==x]['article'].values[0]}")
            row = df_eq[df_eq['id'] == id_sel].iloc[0]
            with st.form("edit_fo24_25"):
                c1, c2, c3 = st.columns(3)
                with c1:
                    u_classe = st.selectbox("Classe", classes_pr02, index=classes_pr02.index(row['classe']) if row['classe'] in classes_pr02 else 0)
                    u_article = st.text_input("Article", value=str(row['article']))
                    u_ref = st.text_input("Numéro de Série / Réf.", value=str(row['reference_serie']))
                    u_cout = st.number_input("Coût Estimé (MAD)", min_value=0.0, value=float(row['cout_estime'] or 0))
                with c2:
                    u_etat = st.selectbox("État", etats_list, index=etats_list.index(row['util_etat']) if row['util_etat'] in etats_list else 0)
                    u_qte = st.number_input("Qté existante", min_value=0, value=int(row['util_quantite'] or 0))
                    u_emp = st.text_input("Emplacement", value=str(row['util_emplacement']))
                    s_qte = st.number_input("Qté en stock", min_value=0, value=int(row['stock_quantite'] or 0))
                    s_loc = st.text_input("Localisation stock", value=str(row['stock_localisation']))
                with c3:
                    u_manq = st.number_input("Qté manquante", min_value=0, value=int(row.get('qte_manquante', 0) or 0))
                    b_achat = st.text_input("Besoin Achat", value=str(row['besoin_achat']))
                    b_repa = st.text_input("Besoin Réparation", value=str(row['besoin_reparation']))
                    dt_rec = st.date_input("Date de Réception", value=parse_date_safe(row['date_reception']))
                    dt_gar = st.date_input("Échéance Garantie", value=parse_date_safe(row['echeance_garantie']))
                    obs = st.text_area("Observations", value=str(row['observations']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    c.execute('''UPDATE fo24_25_equipements SET
                        classe=?, article=?, reference_serie=?, cout_estime=?,
                        util_etat=?, util_quantite=?, util_emplacement=?,
                        stock_quantite=?, stock_localisation=?, qte_manquante=?,
                        besoin_achat=?, besoin_reparation=?,
                        date_reception=?, echeance_garantie=?, observations=? WHERE id=?''', (
                        u_classe, u_article, u_ref, u_cout,
                        u_etat, u_qte, u_emp, s_qte, s_loc, u_manq,
                        b_achat, b_repa, str(dt_rec), str(dt_gar), obs, id_sel
                    ))
                    conn.commit()
                    st.success("Mis à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM fo24_25_equipements WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("Supprimé.")
                    st.rerun()
        else:
            st.info("Aucun équipement enregistré.")

# ==============================================================================
# MODULE 6 : CONSOMMABLES GÉNÉRAUX & PHARMACIE (DPM_FO_26_02 & DPM_FO_27_02)
# ==============================================================================
elif menu == "📦 Consommables & Pharmacie (FO_26 / FO_27)":
    st.markdown(f'<div class="section-title"><h3>📦 DPM_FO_26_02 & DPM_FO_27_02 — Consommations Générales & Pharmaceutiques (Infirmerie / DEA)</h3><span class="section-badge">FO_26_02 / FO_27_02</span></div>', unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["📋 États & Exports Officiels", "➕ Nouvel Article", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        df_c = pd.read_sql_query("SELECT * FROM fo26_27_consommables", conn)
        if not df_c.empty:
            edited_c = st.data_editor(df_c, use_container_width=True, disabled=["id"], num_rows="fixed", key="ed_fo26_27")
            if st.button("💾 Sauvegarder l'édition rapide (FO_26/27)", key="save_fast_fo26"):
                for _, r in edited_c.iterrows():
                    c.execute('''UPDATE fo26_27_consommables SET
                        categorie=?, article=?, emplacement=?,
                        debut_qte=?, debut_prix_unit=?, debut_date_expir=?,
                        livre_qte=?, livre_prix_unit=?,
                        fin_qte=?, fin_prix_unit=?, fin_date_expir=?, observations=? WHERE id=?''', (
                        r['categorie'], r['article'], r['emplacement'],
                        int(r['debut_qte'] or 0), float(r['debut_prix_unit'] or 0), str(r['debut_date_expir']),
                        int(r['livre_qte'] or 0), float(r['livre_prix_unit'] or 0),
                        int(r['fin_qte'] or 0), float(r['fin_prix_unit'] or 0), str(r['fin_date_expir']), r['observations'], int(r['id'])
                    ))
                conn.commit()
                st.success("Tableau mis à jour !")
                st.rerun()

            df_calc = df_c.copy()
            df_calc['Cout des Consommations'] = (
                df_calc['debut_qte'] * df_calc['debut_prix_unit']
                + df_calc['livre_qte'] * df_calc['livre_prix_unit']
                - df_calc['fin_qte'] * df_calc['fin_prix_unit']
            )
            st.metric("Coût Total des Consommations de la période", f"{df_calc['Cout des Consommations'].sum():,.2f} MAD")
        else:
            st.info("Aucun article enregistré.")

        ex1, ex2 = st.columns(2)
        ex1.download_button("📥 Exporter DPM_FO_26_02 Officiel (.xlsx)", data=generate_official_excel_pack("FO_26"), file_name=f"DPM_FO_26_02_Consommations_Generales_{date.today()}.xlsx", use_container_width=True, key="dl_fo26")
        ex2.download_button("📥 Exporter DPM_FO_27_02 Officiel (.xlsx)", data=generate_official_excel_pack("FO_27"), file_name=f"DPM_FO_27_02_Consommations_Pharmaceutiques_{date.today()}.xlsx", use_container_width=True, key="dl_fo27")

    with tab2:
        with st.form("add_fo26_27"):
            c1, c2, c3 = st.columns(3)
            with c1:
                cat = st.selectbox("Formulaire Officiel", ["Consommations Générales (FO_26)", "Pharmacie (FO_27)"])
                art = st.text_input("Article / Produit pharmaceutique")
                emp = st.text_input("Emplacement", value="Station de Pilotage")
                obs = st.text_input("Observation / Contrôle DEA")
            with c2:
                d_qte = st.number_input("Qté Début", min_value=0, value=0)
                d_pu = st.number_input("PU Début (MAD)", min_value=0.0, value=0.0)
                d_exp = st.date_input("Date Expir Début (Si FO_27)", date.today() + timedelta(days=365))
                l_qte = st.number_input("Qté Livrée", min_value=0, value=0)
                l_pu = st.number_input("PU Livré (MAD)", min_value=0.0, value=0.0)
            with c3:
                f_qte = st.number_input("Qté Fin", min_value=0, value=0)
                f_pu = st.number_input("PU Fin (MAD)", min_value=0.0, value=0.0)
                f_exp = st.date_input("Date Expir Fin (Si FO_27)", date.today() + timedelta(days=365))
            if st.form_submit_button("➕ Enregistrer"):
                c.execute('''INSERT INTO fo26_27_consommables (
                    categorie, article, emplacement,
                    debut_qte, debut_prix_unit, debut_date_expir,
                    livre_qte, livre_prix_unit,
                    fin_qte, fin_prix_unit, fin_date_expir, observations
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', (
                    cat, art, emp, d_qte, d_pu, str(d_exp), l_qte, l_pu, f_qte, f_pu, str(f_exp), obs
                ))
                conn.commit()
                st.success("Enregistré !")
                st.rerun()

    with tab3:
        df_c = pd.read_sql_query("SELECT * FROM fo26_27_consommables", conn)
        if not df_c.empty:
            id_sel = st.selectbox("Sélectionner l'ID à modifier ou supprimer", df_c['id'].tolist(), format_func=lambda x: f"ID #{x} — [{df_c[df_c['id']==x]['categorie'].values[0]}] {df_c[df_c['id']==x]['article'].values[0]}")
            row = df_c[df_c['id'] == id_sel].iloc[0]
            with st.form("edit_fo26_27"):
                c1, c2, c3 = st.columns(3)
                cats = ["Consommations Générales (FO_26)", "Pharmacie (FO_27)"]
                with c1:
                    u_cat = st.selectbox("Formulaire", cats, index=cats.index(row['categorie']) if row['categorie'] in cats else 0)
                    u_art = st.text_input("Article", value=str(row['article']))
                    u_emp = st.text_input("Emplacement", value=str(row['emplacement']))
                    u_obs = st.text_input("Observation", value=str(row['observations']))
                with c2:
                    u_dqte = st.number_input("Qté Début", min_value=0, value=int(row['debut_qte'] or 0))
                    u_dpu = st.number_input("PU Début", min_value=0.0, value=float(row['debut_prix_unit'] or 0))
                    u_dexp = st.date_input("Date Expir Début", value=parse_date_safe(row['debut_date_expir']))
                    u_lqte = st.number_input("Qté Livrée", min_value=0, value=int(row['livre_qte'] or 0))
                    u_lpu = st.number_input("PU Livré", min_value=0.0, value=float(row['livre_prix_unit'] or 0))
                with c3:
                    u_fqte = st.number_input("Qté Fin", min_value=0, value=int(row['fin_qte'] or 0))
                    u_fpu = st.number_input("PU Fin", min_value=0.0, value=float(row['fin_prix_unit'] or 0))
                    u_fexp = st.date_input("Date Expir Fin", value=parse_date_safe(row['fin_date_expir']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    c.execute('''UPDATE fo26_27_consommables SET
                        categorie=?, article=?, emplacement=?,
                        debut_qte=?, debut_prix_unit=?, debut_date_expir=?,
                        livre_qte=?, livre_prix_unit=?,
                        fin_qte=?, fin_prix_unit=?, fin_date_expir=?, observations=? WHERE id=?''', (
                        u_cat, u_art, u_emp, u_dqte, u_dpu, str(u_dexp), u_lqte, u_lpu, u_fqte, u_fpu, str(u_fexp), u_obs, id_sel
                    ))
                    conn.commit()
                    st.success("Mis à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM fo26_27_consommables WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("Supprimé.")
                    st.rerun()
        else:
            st.info("Aucun article à modifier.")

# ==============================================================================
# MODULE 7 : PILOTINES — CONSOMMATION & DISPONIBILITÉ (DPM_FO_28_02 ENRICHI)
# ==============================================================================
elif menu == "🚤 Pilotines : Conso & Dispo (DPM_FO_28_02)":
    st.markdown(f'<div class="section-title"><h3>🚤 DPM_FO_28_02 — Registre de Consommation et Disponibilité des Pilotines</h3><span class="section-badge">Annexes A6 & A15 • Franchise 15 j/an</span></div>', unsafe_allow_html=True)
    ctrl_opts = ["Validé (< 5 j)", "En cours", "Écart signalé"]
    tab1, tab2, tab3 = st.tabs(["📋 Registre & Export Officiel FO_28_02", "➕ Nouveau Relevé", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        df_p = pd.read_sql_query("SELECT * FROM fo28_pilotine", conn)
        if not df_p.empty:
            edited_p = st.data_editor(df_p, use_container_width=True, disabled=["id"], num_rows="fixed", key="ed_fo28")
            if st.button("💾 Sauvegarder l'édition rapide (FO_28)", key="save_fast_fo28"):
                for _, r in edited_p.iterrows():
                    c.execute('''UPDATE fo28_pilotine SET
                        nom_pilotine=?, debut_date=?, debut_gasoil=?, debut_lubrif=?,
                        livre_date=?, livre_gasoil=?, livre_lubrif=?,
                        fin_date=?, fin_gasoil=?, fin_lubrif=?,
                        heures_marche=?, jours_indispo=?, controle_facture_5j=?, num_facture=?, observations=? WHERE id=?''', (
                        r['nom_pilotine'], str(r['debut_date']), float(r['debut_gasoil'] or 0), float(r['debut_lubrif'] or 0),
                        str(r['livre_date']), float(r['livre_gasoil'] or 0), float(r['livre_lubrif'] or 0),
                        str(r['fin_date']), float(r['fin_gasoil'] or 0), float(r['fin_lubrif'] or 0),
                        float(r.get('heures_marche', 0) or 0), float(r.get('jours_indispo', 0) or 0),
                        str(r.get('controle_facture_5j', 'Validé (< 5 j)')), str(r.get('num_facture', '') or ''),
                        r['observations'], int(r['id'])
                    ))
                conn.commit()
                st.success("Relevés pilotines mis à jour !")
                st.rerun()

            tot_gas = (df_p['debut_gasoil'] + df_p['livre_gasoil'] - df_p['fin_gasoil']).sum()
            tot_h = df_p['heures_marche'].fillna(0).sum()
            tot_ind = df_p['jours_indispo'].fillna(0).sum()
            conso_lh = (tot_gas / tot_h) if tot_h > 0 else 0.0
            dispo_pct = max(0.0, ((365.0 - tot_ind) / 365.0) * 100.0)

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Gasoil Consommé Total", f"{tot_gas:,.1f} L")
            k2.metric("Conso Moyenne (L/h)", f"{conso_lh:,.2f} L/h", f"{tot_h:,.1f} h de marche")
            k3.metric("Indisponibilité Cumulée", f"{tot_ind:.1f} / 15 j", "Franchise Annexe A6")
            k4.metric("Disponibilité Opérationnelle", f"{dispo_pct:.1f} %", "Cible ≥ 96 %")
        else:
            st.info("Aucun relevé pilotine enregistré.")

        st.download_button(
            "📥 Exporter DPM_FO_28_02 Officiel (.xlsx)",
            data=generate_official_excel_pack("FO_28"),
            file_name=f"DPM_FO_28_02_Pilotines_{date.today()}.xlsx",
            key="dl_fo28"
        )

    with tab2:
        with st.form("add_fo28"):
            c_top1, c_top2 = st.columns(2)
            nom_pil = c_top1.text_input("Identification de la Pilotine", value="Pilotine N°1")
            num_fac = c_top2.text_input("N° Facture Soutes")

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown("**Existant début de période**")
                d_dt = st.date_input("Date Début", date.today() - timedelta(days=30))
                d_gas = st.number_input("Gasoil Début (L)", min_value=0.0, value=0.0)
                d_lub = st.number_input("Lubrif Début (L)", min_value=0.0, value=0.0)
            with c2:
                st.markdown("**Livré durant la période**")
                l_dt = st.date_input("Date Livré", date.today() - timedelta(days=15))
                l_gas = st.number_input("Gasoil Livré (L)", min_value=0.0, value=0.0)
                l_lub = st.number_input("Lubrif Livré (L)", min_value=0.0, value=0.0)
            with c3:
                st.markdown("**Existant Fin de période**")
                f_dt = st.date_input("Date Fin", date.today())
                f_gas = st.number_input("Gasoil Fin (L)", min_value=0.0, value=0.0)
                f_lub = st.number_input("Lubrif Fin (L)", min_value=0.0, value=0.0)

            st.markdown("**Suivi Contractuel & Exploitation (Annexes A6 & A15)**")
            m1, m2, m3 = st.columns(3)
            h_marche = m1.number_input("Heures de marche (h)", min_value=0.0, value=0.0, step=1.0)
            j_indispo = m2.number_input("Jours d'indisponibilité sur la période", min_value=0.0, value=0.0, step=0.5)
            ctrl_5j = m3.selectbox("Contrôle facture soutes sous 5 jours", ctrl_opts)
            obs = st.text_input("Observations")

            if st.form_submit_button("➕ Enregistrer le relevé DPM_FO_28_02"):
                c.execute('''INSERT INTO fo28_pilotine (
                    nom_pilotine, debut_date, debut_gasoil, debut_lubrif,
                    livre_date, livre_gasoil, livre_lubrif,
                    fin_date, fin_gasoil, fin_lubrif,
                    heures_marche, jours_indispo, controle_facture_5j, num_facture, observations
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
                    nom_pil, str(d_dt), d_gas, d_lub, str(l_dt), l_gas, l_lub,
                    str(f_dt), f_gas, f_lub, h_marche, j_indispo, ctrl_5j, num_fac, obs
                ))
                conn.commit()
                st.success("Relevé pilotine enregistré !")
                st.rerun()

    with tab3:
        df_p = pd.read_sql_query("SELECT * FROM fo28_pilotine", conn)
        if not df_p.empty:
            id_sel = st.selectbox("Sélectionner le relevé à modifier ou supprimer", df_p['id'].tolist(), format_func=lambda x: f"ID #{x} — {df_p[df_p['id']==x]['nom_pilotine'].values[0]} ({df_p[df_p['id']==x]['fin_date'].values[0]})")
            row = df_p[df_p['id'] == id_sel].iloc[0]
            with st.form("edit_fo28"):
                c_t1, c_t2 = st.columns(2)
                u_nom = c_t1.text_input("Pilotine", value=str(row['nom_pilotine']))
                u_fac = c_t2.text_input("N° Facture Soutes", value=str(row.get('num_facture', '') or ''))
                c1, c2, c3 = st.columns(3)
                with c1:
                    u_ddt = st.date_input("Date Début", value=parse_date_safe(row['debut_date']))
                    u_dgas = st.number_input("Gasoil Début", min_value=0.0, value=float(row['debut_gasoil'] or 0))
                    u_dlub = st.number_input("Lubrif Début", min_value=0.0, value=float(row['debut_lubrif'] or 0))
                with c2:
                    u_ldt = st.date_input("Date Livré", value=parse_date_safe(row['livre_date']))
                    u_lgas = st.number_input("Gasoil Livré", min_value=0.0, value=float(row['livre_gasoil'] or 0))
                    u_llub = st.number_input("Lubrif Livré", min_value=0.0, value=float(row['livre_lubrif'] or 0))
                with c3:
                    u_fdt = st.date_input("Date Fin", value=parse_date_safe(row['fin_date']))
                    u_fgas = st.number_input("Gasoil Fin", min_value=0.0, value=float(row['fin_gasoil'] or 0))
                    u_flub = st.number_input("Lubrif Fin", min_value=0.0, value=float(row['fin_lubrif'] or 0))
                m1, m2, m3 = st.columns(3)
                u_hm = m1.number_input("Heures de marche (h)", min_value=0.0, value=float(row.get('heures_marche', 0) or 0))
                u_ind = m2.number_input("Jours d'indisponibilité", min_value=0.0, value=float(row.get('jours_indispo', 0) or 0))
                cur_ctrl = str(row.get('controle_facture_5j', 'Validé (< 5 j)') or 'Validé (< 5 j)')
                u_ctrl = m3.selectbox("Contrôle soutes 5 j", ctrl_opts, index=ctrl_opts.index(cur_ctrl) if cur_ctrl in ctrl_opts else 0)
                u_obs = st.text_input("Observations", value=str(row['observations']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    c.execute('''UPDATE fo28_pilotine SET
                        nom_pilotine=?, debut_date=?, debut_gasoil=?, debut_lubrif=?,
                        livre_date=?, livre_gasoil=?, livre_lubrif=?,
                        fin_date=?, fin_gasoil=?, fin_lubrif=?,
                        heures_marche=?, jours_indispo=?, controle_facture_5j=?, num_facture=?, observations=? WHERE id=?''', (
                        u_nom, str(u_ddt), u_dgas, u_dlub, str(u_ldt), u_lgas, u_llub,
                        str(u_fdt), u_fgas, u_flub, u_hm, u_ind, u_ctrl, u_fac, u_obs, id_sel
                    ))
                    conn.commit()
                    st.success("Mis à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM fo28_pilotine WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("Supprimé.")
                    st.rerun()
        else:
            st.info("Aucun relevé disponible.")

# ==============================================================================
# MODULE 8 : REGISTRE DES EPIs (DPM_FO_29_02 ENRICHI NOMINATIF & SOLAS/MED)
# ==============================================================================
elif menu == "🦺 Registre des EPIs (DPM_FO_29_02)":
    st.markdown(f'<div class="section-title"><h3>🦺 DPM_FO_29_02 — Registre Nominatif et Réglementaire des EPIs (SOLAS/MED)</h3><span class="section-badge">FO_29_02</span></div>', unsafe_allow_html=True)
    etats_epi = ["Neuf", "Bon", "Moyen", "À remplacer"]
    tab1, tab2, tab3 = st.tabs(["📋 Registre & Export Officiel FO_29_02", "➕ Nouvel EPI", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        df_e = pd.read_sql_query("SELECT * FROM fo29_epis", conn)
        if not df_e.empty:
            edited_e = st.data_editor(df_e, use_container_width=True, disabled=["id"], num_rows="fixed", key="ed_fo29")
            if st.button("💾 Sauvegarder l'édition rapide (FO_29)", key="save_fast_fo29"):
                for _, r in edited_e.iterrows():
                    c.execute('''UPDATE fo29_epis SET
                        article=?, num_serie=?, affectation_pilote=?,
                        util_nombre=?, util_etat=?, date_mise_en_service=?, dernier_servicing=?, util_echeance=?, util_cout=?,
                        stock_nombre=?, stock_etat=?, stock_echeance=?, stock_cout=?, stock_local=?,
                        besoin_achat=?, besoin_maintenance=?, observations=? WHERE id=?''', (
                        r['article'], str(r.get('num_serie', '') or ''), str(r.get('affectation_pilote', '') or ''),
                        int(r['util_nombre'] or 0), r['util_etat'], str(r.get('date_mise_en_service', '') or ''),
                        str(r.get('dernier_servicing', '') or ''), str(r['util_echeance']), float(r['util_cout'] or 0),
                        int(r['stock_nombre'] or 0), r['stock_etat'], str(r['stock_echeance']), float(r['stock_cout'] or 0), r['stock_local'],
                        r['besoin_achat'], r['besoin_maintenance'], r['observations'], int(r['id'])
                    ))
                conn.commit()
                st.success("Registre EPI mis à jour !")
                st.rerun()
        else:
            st.info("Aucun EPI enregistré.")

        st.download_button(
            "📥 Exporter DPM_FO_29_02 Officiel (.xlsx)",
            data=generate_official_excel_pack("FO_29"),
            file_name=f"DPM_FO_29_02_Registre_EPIs_{date.today()}.xlsx",
            key="dl_fo29"
        )

    with tab2:
        with st.form("add_fo29"):
            t1, t2, t3 = st.columns(3)
            art = t1.text_input("Type d'EPI (ex. Gilet SOLAS 275N, Casque EN 397)")
            num_s = t2.text_input("N° de Série / Référence")
            aff_p = t3.text_input("Affectation nominative (Pilote / Stock)", value="Station / Stock")

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown("**En utilisation & Servicing SOLAS/MED**")
                u_nb = st.number_input("Nombre (Util.)", min_value=0, value=1)
                u_et = st.selectbox("État (Util.)", etats_epi)
                dt_mes = st.date_input("Date mise en service", date.today())
                dt_srv = st.date_input("Dernier servicing", date.today())
                u_ec = st.date_input("Prochaine échéance SOLAS/MED", date.today() + timedelta(days=365))
                u_ct = st.number_input("Coût (Util. MAD)", min_value=0.0, value=0.0)
            with c2:
                st.markdown("**En Stock**")
                s_nb = st.number_input("Nombre (Stock)", min_value=0, value=0)
                s_et = st.selectbox("État (Stock)", etats_epi)
                s_ec = st.date_input("Échéance (Stock)", date.today() + timedelta(days=730))
                s_ct = st.number_input("Coût (Stock MAD)", min_value=0.0, value=0.0)
                s_loc = st.text_input("Local", value="Magasin DPM")
            with c3:
                st.markdown("**Besoins & Observations**")
                b_ach = st.text_input("Besoin Achat", value="Non")
                b_mnt = st.text_input("Besoin Maintenance", value="Servicing annuel station agréée")
                obs = st.text_area("Observations / Certificat")
            if st.form_submit_button("➕ Enregistrer l'EPI dans DPM_FO_29_02"):
                c.execute('''INSERT INTO fo29_epis (
                    article, num_serie, affectation_pilote,
                    util_nombre, util_etat, date_mise_en_service, dernier_servicing, util_echeance, util_cout,
                    stock_nombre, stock_etat, stock_echeance, stock_cout, stock_local,
                    besoin_achat, besoin_maintenance, observations
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
                    art, num_s, aff_p, u_nb, u_et, str(dt_mes), str(dt_srv), str(u_ec), u_ct,
                    s_nb, s_et, str(s_ec), s_ct, s_loc, b_ach, b_mnt, obs
                ))
                conn.commit()
                st.success("EPI enregistré !")
                st.rerun()

    with tab3:
        df_e = pd.read_sql_query("SELECT * FROM fo29_epis", conn)
        if not df_e.empty:
            id_sel = st.selectbox("Sélectionner l'EPI à modifier ou supprimer", df_e['id'].tolist(), format_func=lambda x: f"ID #{x} — {df_e[df_e['id']==x]['article'].values[0]} ({df_e[df_e['id']==x]['affectation_pilote'].values[0]})")
            row = df_e[df_e['id'] == id_sel].iloc[0]
            with st.form("edit_fo29"):
                t1, t2, t3 = st.columns(3)
                u_art = t1.text_input("Type d'EPI", value=str(row['article']))
                u_ns = t2.text_input("N° Série / Réf.", value=str(row.get('num_serie', '') or ''))
                u_aff = t3.text_input("Affectation (Pilote / Stock)", value=str(row.get('affectation_pilote', 'Station / Stock') or ''))
                c1, c2, c3 = st.columns(3)
                with c1:
                    u_nb = st.number_input("Nombre (Util.)", min_value=0, value=int(row['util_nombre'] or 0))
                    u_et = st.selectbox("État (Util.)", etats_epi, index=etats_epi.index(row['util_etat']) if row['util_etat'] in etats_epi else 0)
                    u_mes = st.date_input("Date mise en service", value=parse_date_safe(row.get('date_mise_en_service')))
                    u_srv = st.date_input("Dernier servicing", value=parse_date_safe(row.get('dernier_servicing')))
                    u_ec = st.date_input("Prochaine échéance", value=parse_date_safe(row['util_echeance']))
                    u_ct = st.number_input("Coût (Util. MAD)", min_value=0.0, value=float(row['util_cout'] or 0))
                with c2:
                    s_nb = st.number_input("Nombre (Stock)", min_value=0, value=int(row['stock_nombre'] or 0))
                    s_et = st.selectbox("État (Stock)", etats_epi, index=etats_epi.index(row['stock_etat']) if row['stock_etat'] in etats_epi else 0)
                    s_ec = st.date_input("Échéance (Stock)", value=parse_date_safe(row['stock_echeance']))
                    s_ct = st.number_input("Coût (Stock MAD)", min_value=0.0, value=float(row['stock_cout'] or 0))
                    s_loc = st.text_input("Local", value=str(row['stock_local']))
                with c3:
                    b_ach = st.text_input("Besoin Achat", value=str(row['besoin_achat']))
                    b_mnt = st.text_input("Besoin Maintenance", value=str(row['besoin_maintenance']))
                    obs = st.text_area("Observations", value=str(row['observations']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    c.execute('''UPDATE fo29_epis SET
                        article=?, num_serie=?, affectation_pilote=?,
                        util_nombre=?, util_etat=?, date_mise_en_service=?, dernier_servicing=?, util_echeance=?, util_cout=?,
                        stock_nombre=?, stock_etat=?, stock_echeance=?, stock_cout=?, stock_local=?,
                        besoin_achat=?, besoin_maintenance=?, observations=? WHERE id=?''', (
                        u_art, u_ns, u_aff, u_nb, u_et, str(u_mes), str(u_srv), str(u_ec), u_ct,
                        s_nb, s_et, str(s_ec), s_ct, s_loc, b_ach, b_mnt, obs, id_sel
                    ))
                    conn.commit()
                    st.success("EPI mis à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM fo29_epis WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("EPI supprimé.")
                    st.rerun()
        else:
            st.info("Aucun EPI enregistré.")

# ==============================================================================
# MODULE 9 : CHECKLISTS SPÉCIFICATIONS D'ACHAT & MAINTENANCE (CL_06_02 & CL_07_02)
# ==============================================================================
elif menu == "✅ Checklists Achats & Maint. (CL_06 / CL_07)":
    st.markdown(f'<div class="section-title"><h3>✅ DPM_CL_06_02 (Spécifications d\'Achat) & DPM_CL_07_02 (Utilisation & Maintenance)</h3><span class="section-badge">Pré-remplies v{VERSION_DOC}</span></div>', unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["📋 Checklists & Export Officiel", "➕ Nouvelle Fiche", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        df_cl = pd.read_sql_query("SELECT * FROM cl06_07_checklists", conn)
        if not df_cl.empty:
            edited_cl = st.data_editor(df_cl, use_container_width=True, disabled=["id"], num_rows="fixed", key="ed_cl06_07")
            if st.button("💾 Sauvegarder l'édition rapide (CL_06/07)", key="save_fast_cl"):
                for _, r in edited_cl.iterrows():
                    c.execute('''UPDATE cl06_07_checklists SET
                        type_checklist=?, equipement_rubrique=?, specifications_achat=?,
                        recommandations_utilisation=?, recommandations_maintenance=?, observations=? WHERE id=?''', (
                        r['type_checklist'], r['equipement_rubrique'], r['specifications_achat'],
                        r['recommandations_utilisation'], r['recommandations_maintenance'], r['observations'], int(r['id'])
                    ))
                conn.commit()
                st.success("Checklists mises à jour !")
                st.rerun()
        else:
            st.info("Aucune checklist enregistrée.")

        st.download_button(
            "📥 Exporter DPM_CL_06_02 & DPM_CL_07_02 Officiels (.xlsx)",
            data=generate_official_excel_pack("CL_06_07"),
            file_name=f"DPM_CL_06_07_02_Checklists_{date.today()}.xlsx",
            key="dl_cl06_07"
        )

    with tab2:
        with st.form("add_cl"):
            eq = st.text_input("Équipement critique / Rubrique")
            spec = st.text_area("Principales Spécifications d'Achat (DPM_CL_06_02)")
            rec_u = st.text_area("Recommandations d'Utilisation (DPM_CL_07_02)")
            rec_m = st.text_area("Recommandations de Maintenance (DPM_CL_07_02)")
            obs = st.text_input("Observations")
            if st.form_submit_button("➕ Enregistrer"):
                c.execute('''INSERT INTO cl06_07_checklists (
                    type_checklist, equipement_rubrique, specifications_achat,
                    recommandations_utilisation, recommandations_maintenance, observations
                ) VALUES (?,?,?,?,?,?)''', ("DPM_CL_06_02 & DPM_CL_07_02", eq, spec, rec_u, rec_m, obs))
                conn.commit()
                st.success("Fiche enregistrée !")
                st.rerun()

    with tab3:
        df_cl = pd.read_sql_query("SELECT * FROM cl06_07_checklists", conn)
        if not df_cl.empty:
            id_sel = st.selectbox("Sélectionner la fiche à modifier ou supprimer", df_cl['id'].tolist(), format_func=lambda x: f"ID #{x} — {df_cl[df_cl['id']==x]['equipement_rubrique'].values[0]}")
            row = df_cl[df_cl['id'] == id_sel].iloc[0]
            with st.form("edit_cl"):
                u_eq = st.text_input("Équipement critique", value=str(row['equipement_rubrique']))
                u_spec = st.text_area("Spécifications d'Achat (DPM_CL_06_02)", value=str(row['specifications_achat']))
                u_recu = st.text_area("Recommandations d'Utilisation (DPM_CL_07_02)", value=str(row['recommandations_utilisation']))
                u_recm = st.text_area("Recommandations de Maintenance (DPM_CL_07_02)", value=str(row['recommandations_maintenance']))
                u_obs = st.text_input("Observations", value=str(row['observations']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    c.execute('''UPDATE cl06_07_checklists SET
                        equipement_rubrique=?, specifications_achat=?,
                        recommandations_utilisation=?, recommandations_maintenance=?, observations=? WHERE id=?''',
                        (u_eq, u_spec, u_recu, u_recm, u_obs, id_sel))
                    conn.commit()
                    st.success("Fiche mise à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM cl06_07_checklists WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("Fiche supprimée.")
                    st.rerun()
        else:
            st.info("Aucune fiche checklist enregistrée.")

# ==============================================================================
# MODULE 10 : PRÉPARATION DU BUDGET (DPM_FO_30_02 — OPEX / CAPEX / RÉSERVE 5 %)
# ==============================================================================
elif menu == "💰 Préparation du Budget (DPM_FO_30_02)":
    st.markdown(f'<div class="section-title"><h3>💰 DPM_FO_30_02 — Formulaire de Préparation du Budget de La DPM</h3><span class="section-badge">OPEX / CAPEX / Réserve 5 %</span></div>', unsafe_allow_html=True)
    types_bud = ["CAPEX — Investissements", "OPEX — Fonctionnement, Maintenances, Formations & Pilotines"]
    classes_bud = [
        "Radios Portatives VHF ATEX", "Systèmes PPU & Cartes ENC", "Simulateur de pilotage",
        "Parc des Pilotines (Affrètement & Soutes)", "EPIs & Workwear", "Formations",
        "Vigie du Pilotage", "Ameublement & Informatique", "Consommations Générales",
        "Infirmerie / Pharmacie", "Infrastructures & Travaux", "Autre"
    ]

    tab1, tab2, tab3 = st.tabs(["📊 Formulaire Officiel & Export FO_30_02", "➕ Ajouter une Ligne Budgétaire", "✏️ Modifier / 🗑️ Supprimer"])

    with tab1:
        if st.button("🔄 Synchroniser depuis les équipements critiques (FO_31) & équipements (FO_24/25)", key="btn_sync_budget"):
            df_cr_sync = pd.read_sql_query("SELECT categorie, SUM(cout_mad) as total_cout FROM fo31_equipements_critiques GROUP BY categorie", conn)
            for _, r_cr in df_cr_sync.iterrows():
                if float(r_cr['total_cout'] or 0) > 0:
                    c.execute("SELECT COUNT(*) FROM fo30_budget_lignes WHERE classe_rubrique=?", (r_cr['categorie'],))
                    if c.fetchone()[0] == 0:
                        c.execute('''INSERT INTO fo30_budget_lignes (
                            type_ligne, classe_rubrique, article_investissement, justification,
                            prix_unitaire_estime, besoin_unites_estime, cout_estime_n, cout_engage,
                            qte_annee_prec, cout_annee_prec, hors_fixe, observations
                        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', (
                            "CAPEX — Investissements", r_cr['categorie'], f"Dotation consolidée {r_cr['categorie']}",
                            "Consolidation automatique depuis DPM_FO_31_02",
                            float(r_cr['total_cout']), 1.0, float(r_cr['total_cout']), float(r_cr['total_cout']),
                            0.0, 0.0, "Oui", "Synchronisé automatiquement"
                        ))
            conn.commit()
            st.success("Synchronisation budgétaire effectuée !")
            st.rerun()

        df_b = pd.read_sql_query("SELECT * FROM fo30_budget_lignes", conn)
        if not df_b.empty:
            df_b['Variation (MAD)'] = df_b['cout_estime_n'] - df_b['cout_annee_prec']
            df_opex_b = df_b[df_b['type_ligne'].apply(is_opex_line)]
            df_capex_b = df_b[~df_b['type_ligne'].apply(is_opex_line)]

            st.markdown("##### Partie 1 — Fonctionnement, Maintenances, Formations et Pilotines (OPEX)")
            st.dataframe(df_opex_b[['id', 'classe_rubrique', 'article_investissement', 'prix_unitaire_estime', 'besoin_unites_estime', 'cout_estime_n', 'cout_engage', 'cout_annee_prec', 'Variation (MAD)', 'hors_fixe', 'observations']], use_container_width=True, hide_index=True)

            st.markdown("##### Partie 2 — Investissements (CAPEX)")
            st.dataframe(df_capex_b[['id', 'classe_rubrique', 'article_investissement', 'justification', 'cout_estime_n', 'cout_engage', 'cout_annee_prec', 'Variation (MAD)', 'hors_fixe', 'observations']], use_container_width=True, hide_index=True)

            soustotal_n = df_b['cout_estime_n'].sum()
            tot_eng = df_b['cout_engage'].fillna(0).sum()
            base_hf = df_b[df_b['hors_fixe'].fillna('Oui').astype(str).str.lower() == 'oui']['cout_estime_n'].sum()
            reserve_5 = round(base_hf * 0.05, 2)
            total_avec_res = soustotal_n + reserve_5
            taux_ex = (tot_eng / soustotal_n * 100.0) if soustotal_n > 0 else 0.0

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Sous-total CAPEX + OPEX", f"{soustotal_n:,.2f} MAD")
            k2.metric("Réserve 5 % (hors fixe)", f"{reserve_5:,.2f} MAD")
            k3.metric("Total Budget N", f"{total_avec_res:,.2f} MAD")
            k4.metric("Taux d'exécution (KPI 4)", f"{taux_ex:.1f} %", f"Engagé : {tot_eng:,.0f} MAD")
        else:
            st.info("Aucune ligne budgétaire enregistrée.")

        st.download_button(
            "📥 Exporter DPM_FO_30_02 Officiel (.xlsx)",
            data=generate_official_excel_pack("FO_30"),
            file_name=f"DPM_FO_30_02_Preparation_Budget_{date.today()}.xlsx",
            key="dl_fo30"
        )

    with tab2:
        with st.form("add_fo30"):
            c1, c2 = st.columns(2)
            with c1:
                tl = st.selectbox("Section `DPM_FO_30_02`", types_bud)
                cl = st.selectbox("Classe `DPM_PR_02_02`", classes_bud)
                art = st.text_input("Article / Poste / Investissement")
                justif = st.text_area("Justifications opérationnelles / SM ISPO")
                hf = st.selectbox("Soumis à la réserve prudente 5 % (hors forfait fixe) ?", ["Oui", "Non"])
            with c2:
                pu = st.number_input("Prix Unitaire Estimé (MAD)", min_value=0.0, value=0.0, step=100.0)
                qte_n = st.number_input("Besoins annuels estimés (Unités)", min_value=0.0, value=1.0)
                eng_n = st.number_input("Montant déjà engagé N (MAD)", min_value=0.0, value=0.0, step=100.0)
                qte_prec = st.number_input("Quantité année précédente", min_value=0.0, value=0.0)
                cout_prec = st.number_input("Réalisé année précédente (MAD)", min_value=0.0, value=0.0)
                obs = st.text_input("Observations")
            if st.form_submit_button("➕ Enregistrer dans DPM_FO_30_02"):
                cout_n = pu * qte_n
                c.execute('''INSERT INTO fo30_budget_lignes (
                    type_ligne, classe_rubrique, article_investissement, justification,
                    prix_unitaire_estime, besoin_unites_estime, cout_estime_n, cout_engage,
                    qte_annee_prec, cout_annee_prec, hors_fixe, observations
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', (
                    tl, cl, art, justif, pu, qte_n, cout_n, eng_n, qte_prec, cout_prec, hf, obs
                ))
                conn.commit()
                st.success("Ligne budgétaire enregistrée !")
                st.rerun()

    with tab3:
        df_b = pd.read_sql_query("SELECT * FROM fo30_budget_lignes", conn)
        if not df_b.empty:
            id_sel = st.selectbox("Sélectionner la ligne à modifier ou supprimer", df_b['id'].tolist(), format_func=lambda x: f"ID #{x} — [{df_b[df_b['id']==x]['type_ligne'].values[0]}] {df_b[df_b['id']==x]['article_investissement'].values[0]}")
            row = df_b[df_b['id'] == id_sel].iloc[0]
            with st.form("edit_fo30"):
                c1, c2 = st.columns(2)
                with c1:
                    u_tl = st.selectbox("Section", types_bud, index=types_bud.index(row['type_ligne']) if row['type_ligne'] in types_bud else 0)
                    u_cl = st.selectbox("Classe", classes_bud, index=classes_bud.index(row['classe_rubrique']) if row['classe_rubrique'] in classes_bud else 0)
                    u_art = st.text_input("Article / Investissement", value=str(row['article_investissement']))
                    u_just = st.text_area("Justifications", value=str(row['justification']))
                    cur_hf = str(row.get('hors_fixe', 'Oui') or 'Oui')
                    u_hf = st.selectbox("Soumis à réserve 5 % (hors fixe) ?", ["Oui", "Non"], index=0 if cur_hf == "Oui" else 1)
                with c2:
                    u_pu = st.number_input("Prix Unitaire Estimé (MAD)", min_value=0.0, value=float(row['prix_unitaire_estime'] or 0))
                    u_qten = st.number_input("Besoins estimés (Unités)", min_value=0.0, value=float(row['besoin_unites_estime'] or 0))
                    u_eng = st.number_input("Montant engagé N (MAD)", min_value=0.0, value=float(row.get('cout_engage', 0) or 0))
                    u_qteprec = st.number_input("Quantité année précédente", min_value=0.0, value=float(row['qte_annee_prec'] or 0))
                    u_coutprec = st.number_input("Réalisé année précédente (MAD)", min_value=0.0, value=float(row['cout_annee_prec'] or 0))
                    u_obs = st.text_input("Observations", value=str(row['observations']))
                b1, b2 = st.columns(2)
                if b1.form_submit_button("💾 Enregistrer les modifications"):
                    u_coutn = u_pu * u_qten
                    c.execute('''UPDATE fo30_budget_lignes SET
                        type_ligne=?, classe_rubrique=?, article_investissement=?, justification=?,
                        prix_unitaire_estime=?, besoin_unites_estime=?, cout_estime_n=?, cout_engage=?,
                        qte_annee_prec=?, cout_annee_prec=?, hors_fixe=?, observations=? WHERE id=?''', (
                        u_tl, u_cl, u_art, u_just, u_pu, u_qten, u_coutn, u_eng, u_qteprec, u_coutprec, u_hf, u_obs, id_sel
                    ))
                    conn.commit()
                    st.success("Ligne budgétaire mise à jour !")
                    st.rerun()
                if b2.form_submit_button("🗑️ Supprimer définitivement"):
                    c.execute("DELETE FROM fo30_budget_lignes WHERE id=?", (id_sel,))
                    conn.commit()
                    st.warning("Ligne budgétaire supprimée.")
                    st.rerun()
        else:
            st.info("Aucune ligne budgétaire enregistrée.")

# ==============================================================================
# 6. PIED DE PAGE OFFICIEL DE L'APPLICATION (VERSION 02)
# ==============================================================================
st.markdown(f"""
<div class="nwm-footer">
    <strong>NADOR WEST MED — La DPM</strong> • Système de Management ISPO (SM ISPO) • Gestion des Ressources Matérielles (Version {VERSION_DOC})<br>
    Référentiel : DPM_PR_02_02 | DPM_FI_02_02 | Formulaires DPM_FO_23_02 à DPM_FO_32_02 | Checklists DPM_CL_06_02 & DPM_CL_07_02
</div>
""", unsafe_allow_html=True)

# === FIN DU SCRIPT APP.PY (VERSION 02 ALIGNÉE SM ISPO) ===
