import requests
import sys
from datetime import datetime
from dateutil.relativedelta import relativedelta
from login_ing import get_login

# Ce script automatise la maintenance des paniers d'achat.
# Il effectue deux types de nettoyages :
# 1. Suppression des paniers qui n'ont pas de client associé (account_id is None).
# 2. Suppression des articles de plus de 3 mois pour des ateliers spécifiques (printer_id).
# 3. Suppression des paniers devenus vides après le nettoyage des articles.

# Authentification via le module login_ing
headers = get_login()
if headers is None:
    print("Erreur : Impossible de récupérer les identifiants de connexion.")
    input("Appuyez sur Entrée pour quitter...")
    sys.exit()

# Configuration des paramètres de nettoyage
today = datetime.today()
# Délai de 3 mois pour considérer un article comme obsolète
limit_date_dt = today - relativedelta(months=3)
limit_date_str = limit_date_dt.strftime('%Y-%m-%d')

# Liste des IDs d'ateliers (printers) concernés par la restriction de délai
# Atelier 26, Atelier 99, Atelier 17, Atelier 74, Atelier 33
printer_ids_to_clean = [7, 46, 2, 3, 39]

print(f"Date limite de conservation : {limit_date_str}")

# URL de base pour récupérer les paniers avec leurs relations (Clients, Articles, Commandes)
base_url = "https://api.imprimerie-europeenne.com/v1/backend/carts"
query_params = "contain=Customers,CartItems,CartItems.Orders"

try:
    # 1. Récupération du nombre total de pages
    response = requests.get(f"{base_url}?{query_params}", headers=headers)
    response.raise_for_status()
    pagination = response.json().get('pagination', {})
    total_pages = pagination.get('page_count', 1)
    
    print(f"Nombre de pages à traiter : {total_pages}")

    # On stocke tous les paniers à traiter pour éviter les problèmes d'index lors de la pagination pendant les DELETE
    all_carts = []
    for page in range(1, total_pages + 1):
        print(f"Récupération de la page {page}...")
        resp = requests.get(f"{base_url}?{query_params}&page={page}", headers=headers)
        if resp.status_code == 200:
            all_carts.extend(resp.json().get('data', []))

    print(f"Total de {len(all_carts)} paniers récupérés. Début du traitement...")

    for cart in all_carts:
        cart_id = cart.get('id')
        account_id = cart.get('account_id')
        created_at = cart.get('created_at', '')
        items = cart.get('cart_items', [])

        # CAS 1 : Panier sans client associé -> Suppression directe du panier
        if account_id is None:
            print(f"Suppression du panier {cart_id} (Aucun client associé)")
            # On supprime d'abord les items pour être propre (même si l'API backend pourrait le faire en cascade)
            for item in items:
                item_id = item['id']
                requests.delete(f"https://api.imprimerie-europeenne.com/v1/frontend/cart-items/{item_id}", headers=headers)
            
            requests.delete(f"{base_url}/{cart_id}", headers=headers)
            continue

        # CAS 2 : Nettoyage des articles obsolètes par atelier
        items_remaining = len(items)
        for item in items:
            item_id = item.get('id')
            item_printer_id = item.get('printer_id')
            item_created_at = item.get('created_at', '')
            
            # Si l'article n'est pas lié à une commande ET qu'il dépasse le délai pour les ateliers cibles
            if not item.get('order') and item_printer_id in printer_ids_to_clean:
                if item_created_at < limit_date_str:
                    print(f"Suppression de l'article {item_id} (Atelier {item_printer_id}, obsolète depuis {item_created_at})")
                    del_resp = requests.delete(f"https://api.imprimerie-europeenne.com/v1/frontend/cart-items/{item_id}", headers=headers)
                    if del_resp.status_code in [200, 204]:
                        items_remaining -= 1

        # CAS 3 : Suppression du panier s'il est devenu vide suite au nettoyage des articles
        if items_remaining == 0 and len(items) > 0:
            print(f"Suppression du panier {cart_id} devenu vide.")
            requests.delete(f"{base_url}/{cart_id}", headers=headers)

except Exception as e:
    print(f"Une erreur est survenue pendant l'exécution : {e}")

input("Nettoyage terminé. Appuyez sur Entrée pour quitter.")
sys.exit()
        
