
import random
from data import ACHIEVEMENT_NAMES

class BaseAgent:
    """Odpowiednik dawnego Entity."""
    def __init__(self, identity, hp_pool):
        self.name = identity
        self.health = hp_pool
        self.max_health = hp_pool

    @property
    def alive(self):
        return self.health > 0

    def take_damage(self, dmg_value):
        self.health -= dmg_value
        if self.health < 0:
            self.health = 0

    def heal(self, heal_value):
        self.health += heal_value
        if self.health > self.max_health:
            self.health = self.max_health

class Item:
    """Zachowany zestaw atrybutów przedmiotu."""
    def __init__(self, name, description, heal=0, damage=0, price=0):
        self.name = name
        self.description = description
        self.heal = heal
        self.damage = damage
        self.price = price

class BlackMarket:
    """Odpowiednik dawnego Shop."""
    def __init__(self, stock_list):
        self.items = stock_list

    def display_stock(self):
        print("\n=== CZARNY RYNEK ===")
        for idx, item in enumerate(self.items, 1):
            print(f"{idx} - {item.name} ({item.price} kredytow)")
            print(f"    {item.description}")

    def execute_purchase(self, selection, user_agent):
        if not selection.isdigit():
            print("Technik handlowy nie rozumie twojego zapytania.")
            return

        pos = int(selection) - 1
        if pos < 0 or pos >= len(self.items):
            print("Brak takiego podzespolu na stanie.")
            return

        target_item = self.items[pos]
        if user_agent.gold >= target_item.price:
            user_agent.gold -= target_item.price
            user_agent.add_item(
                Item(target_item.name, target_item.description, target_item.heal, target_item.damage, target_item.price)
            )
            print("Zainstalowano w ekwipunku:", target_item.name)
        else:
            print("Za malo kredytow na koncie sieciowym.")

class HackingJournal:
    """Odpowiednik dawnego Journal."""
    def __init__(self):
        self.notes = []
        self.achievements = []

    def record_log(self, text_log):
        if text_log not in self.notes:
            self.notes.append(text_log)

    def print_logs(self):
        if not self.notes:
            print("Brak zarejestrowanych logow systemowych.")
            return
        print("\n====== DZIENNIK LOGOW ======")
        for log in self.notes:
            print("-", log)
        print("============================")

    def unlock_achievement(self, ach_id):
        if ach_id not in self.achievements:
            self.achievements.append(ach_id)
            print("Osiagniecie odblokowane:", ach_id)

    def print_achievements(self):
        print("\n====== STATUS OSIAGNIEC ======")
        for name in ACHIEVEMENT_NAMES:
            status = "[x]" if name in self.achievements else "[ ]"
            print(status, name)
        print("==============================")

class SystemClock:
    """Odpowiednik dawnego GameClock."""
    def __init__(self):
        self.day = 1
        self.weather = "pochmurno"

    def advance_cycle(self):
        self.day += 1
        self.update_network_status()

    def update_network_status(self):
        roll = random.randint(1, 5)
        if roll == 1:
            self.weather = "slonce"
        elif roll == 2:
            self.weather = "deszcz"
        elif roll == 3:
            self.weather = "wiatr"
        elif roll == 4:
            self.weather = "pochmurno"
        else:
            self.weather = "dym"

class Enemy(BaseAgent):
    """Odpowiednik dawnego Enemy."""
    def __init__(self, identity, hp_pool, base_dmg, reward_gold, reward_xp):
        super().__init__(identity, hp_pool)
        self.damage = base_dmg
        self.gold = reward_gold
        self.exp = reward_xp

    def execute_attack(self):
        return random.randint(1, self.damage)

class Netrunner(BaseAgent):
    """Odpowiednik dawnego Player."""
    def __init__(self, alias):
        super().__init__(alias, 25)
        self.gold = 0
        self.level = 1
        self.exp = 0
        self.rested = False
        self.herbs = 0
        self.reputation = 0
        self.training = 0
        self.defense = 0
        self.inventory = []
        self.current_room = None
        self.journal = HackingJournal()

    def add_item(self, item_obj):
        self.inventory.append(item_obj)

    def print_hardware(self):
        if not self.inventory:
            print("Twoj deck pamieci jest calkowicie pusty.")
            return
        print("\nZasoby decku:")
        for item in self.inventory:
            info = f"- {item.name}: {item.description}"
            if item.damage > 0:
                info += f" (obrazenia +{item.damage})"
            if item.heal > 0:
                info += f" (leczenie {item.heal} hp)"
            print(info)

    def process_xp(self, xp_amount):
        self.exp += xp_amount
        print("Pobrano danych:", xp_amount, "EXP.")
        if self.exp >= 10:
            self.level += 1
            self.exp -= 10
            self.max_health += 5
            self.health = self.max_health
            print("Uaktualniono firmware do Poziomu", self.level)
            print("Maksymalna stabilnosc ukladu wzrosla do", self.max_health)

    def add_note(self, text):
        self.journal.record_log(text)

    def show_notes(self):
        self.journal.print_logs()

    def add_achievement(self, code):
        self.journal.unlock_achievement(code)

    def show_achievements(self):
        self.journal.print_achievements()

class GridNode:
    """Odpowiednik dawnego Room."""
    def __init__(self, node_title, description_text):
        self.name = node_title
        self.description = description_text
        self.items = []
        self.enemy = None
        self.exits = {}
        self.locked = False
        self.visited = False

    def render_node(self):
        print("\n==========")
        print(self.name)
        print(self.description)
        if not self.visited:
            print("Wykryto unikalny podpis cyfrowy tego sektora.")
            self.visited = True
        if self.enemy and self.enemy.alive:
            print("Zarejestrowano wrogi proces:", self.enemy.name)
        if self.items:
            print("Pliki / Obiekty:")
            for item in self.items:
                print("-", item.name)
        print("Sasiadujace wezly:")
        for destination in self.exits:
            print("-", destination)
        print("==========")



