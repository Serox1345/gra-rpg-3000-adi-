import random
from data import QUEST_HINTS, ROOM_DETAILS, STORY_CHAPTERS, TRAVEL_RUMORS
from models import Enemy, SystemClock, Item, Netrunner, GridNode, BlackMarket

class Game:
    def __init__(self):
        self.player = Netrunner("Haker")
        self.rooms = {}
        self.quest_done = False
        self.clock = SystemClock()
        self.rumor_index = 0
        self.chronicle_read = 0
        self.village_helped = False
        self.river_blessed = False
        self.secret_counter = 0
        self.running = True
        
        self.build_cyber_grid()
        self.setup_command_map()

    def build_cyber_grid(self):

        sword = Item("miecz", "Stary miecz znaleziony w jaskini", damage=4)
        axe = Item("topor", "Ciezki topor drwala", damage=3)
        potion = Item("mikstura", "Leczy 5 hp", heal=5, price=5)
        big_potion = Item("duza_mikstura", "Leczy 10 hp", heal=10, price=10)
        key = Item("klucz", "Stary klucz do bramy smoka")
        amulet = Item("amulet", "Amulet straznika, dodaje odwagi")
        treasure = Item("klejnot", "Legendarny klejnot spod gory")

        goblin = Enemy("goblin", 10, 3, 5, 5)
        wolf = Enemy("wilk", 8, 3, 3, 4)
        bandit = Enemy("bandyta", 12, 4, 8, 5)
        skeleton = Enemy("szkielet", 15, 4, 10, 6)
        guardian = Enemy("straznik", 18, 5, 15, 8)
        dragon = Enemy("smok", 30, 6, 50, 10)

        village = GridNode("Wioska", "Mala wioska lezy u stop czarnej gory. Ludzie mowia szeptem o smoku.")
        forest = GridNode("Las", "Ciemny las pelny trzaskajacych galezi i dziwnych cieni.")
        hut = GridNode("Chata drwala", "Opuszczona chata pachnie dymem i mokrym drewnem.")
        river = GridNode("Rzeka", "Szeroka rzeka przecina droge. Na brzegu widac slady walki.")
        cave = GridNode("Jaskinia", "Wilgotna i ciemna jaskinia prowadzi pod gore.")
        shrine = GridNode("Kapliczka", "Stara kamienna kapliczka. Na scianie widnieje znak smoka.")
        treasury = GridNode("Skarbiec", "Pokoj pelny zlota, skrzyn i starych sztandarow.")
        gate = GridNode("Brama Smoka", "Zelazna brama blokuje wejscie do ostatniej sali.")
        dragon_room = GridNode("Sala Smoka", "Ogromna sala pelna ognia. W powietrzu czuc siarke.")

        gate.locked = True

        village.exits["polnoc"] = forest
        village.exits["wschod"] = river
        forest.exits["poludnie"] = village
        forest.exits["zachod"] = hut
        forest.exits["wschod"] = cave
        hut.exits["wschod"] = forest
        river.exits["zachod"] = village
        river.exits["polnoc"] = shrine
        shrine.exits["poludnie"] = river
        shrine.exits["zachod"] = cave
        cave.exits["zachod"] = forest
        cave.exits["wschod"] = shrine
        cave.exits["polnoc"] = treasury
        treasury.exits["poludnie"] = cave
        treasury.exits["wschod"] = gate
        gate.exits["zachod"] = treasury
        gate.exits["wschod"] = dragon_room
        dragon_room.exits["zachod"] = gate

        forest.enemy = goblin
        hut.enemy = wolf
        river.enemy = bandit
        cave.enemy = skeleton
        treasury.enemy = guardian
        dragon_room.enemy = dragon

        village.items.append(potion)
        hut.items.append(axe)
        cave.items.append(sword)
        shrine.items.append(amulet)
        treasury.items.append(key)
        dragon_room.items.append(treasure)

        self.rooms = {
            "village": village, "forest": forest, "hut": hut, "river": river,
            "cave": cave, "shrine": shrine, "treasury": treasury, "gate": gate, "dragon_room": dragon_room
        }

        self.market_terminal = BlackMarket([
            Item("mikstura", "Leczy 5 hp", heal=5, price=5),
            Item("duza_mikstura", "Leczy 10 hp", heal=10, price=10),
        ])

        self.player.current_room = village

    def setup_command_map(self):
        self.cmd_dictionary = {
            "pomoc": lambda t: self.display_help(),
            "idz": lambda t: self.execute_move(t),
            "wez": lambda t: self.download_item(t),
            "atak": lambda t: self.trigger_combat(),
            "uzyj": lambda t: self.deploy_item(t),
            "obejrzyj": lambda t: self.analyze_target(t),
            "status": lambda t: self.view_status(),
            "ekwipunek": lambda t: self.player.print_hardware(),
            "odpocznij": lambda t: self.recharge_system(),
            "rozmawiaj": lambda t: self.query_npc(),
            "sklep": lambda t: self.access_market(),
            "mapa": lambda t: self.display_network_map(),
            "kronika": lambda t: self.read_archive_log(t),
            "plotka": lambda t: self.intercept_rumor(),
            "zbadaj": lambda t: self.scan_sector(),
            "zbierz": lambda t: self.harvest_data_fragments(),
            "notatki": lambda t: self.player.show_notes(),
            "zadania": lambda t: self.inspect_subroutines(t),
            "trening": lambda t: self.optimize_neuromods(),
            "pomoz": lambda t: self.assist_node(),
            "czas": lambda t: self.get_time_metrics(),
            "czekaj": lambda t: self.suspend_thread(),
            "osiagniecia": lambda t: self.player.show_achievements(),
            "wyjdz": lambda t: self.terminate_session()
        }

    def start(self):
        print("Dawno temu smok zabral klejnot, ktory chronil krolestwo.")
        print("Od tamtej pory pola wysychaja, a nocami slychac ryk spod gory.")
        print("Twoim celem jest pokonac smoka i odzyskac legendarny klejnot.")
        print("Wpisz 'pomoc' aby zobaczyc komendy.")
        self.player.add_note("Cel glowny: pokonac smoka i odzyskac klejnot.")
        self.player.add_achievement("Pierwszy krok")

        init_choice = input("\nStarzec pyta: Chcesz miksture na start? (tak/nie): ").lower()
        if init_choice == "tak":
            self.player.add_item(Item("mikstura", "Leczy 5 hp", heal=5, price=5))
            print("Starzec daje ci miksture.")
        else:
            print("Starzec kiwa glowa i mowi: Odwaga tez jest zapasem.")

        while self.running and self.player.alive:
            current_node = self.player.current_room
            current_node.render_node()

            if current_node.enemy and current_node.enemy.alive:
                print("\nWrog blokuje droge!")

            raw_input = input("\n> ").lower().split()
            if not raw_input:
                continue

            action_key = raw_input[0]
            argument = raw_input[1] if len(raw_input) > 1 else ""

            if action_key in self.cmd_dictionary:
                self.cmd_dictionary[action_key](argument)
            else:
                print("Nieznana komenda.")

            if self.player.health <= 0:
                print("\nZgineles.")
                self.running = False

        print("\nKoniec gry.")

    def display_help(self):
        print("""
Komendy:
idz [kierunek]
wez [przedmiot]
atak
uzyj [przedmiot]
obejrzyj [przedmiot]
ekwipunek
status
odpocznij
rozmawiaj
sklep
mapa
kronika [numer]
plotka
zbadaj
zbierz
notatki
zadania [nazwa]
trening
pomoz
czas
czekaj
osiagniecia
wyjdz
        """)

    def execute_move(self, vector):
        active_node = self.player.current_room
        if vector in active_node.exits:
            if active_node.enemy and active_node.enemy.alive:
                print("Musisz pokonac przeciwnika!")
                return

            target_node = active_node.exits[vector]
            if target_node.locked:
                if self.player_has_token("klucz"):
                    print("Otwierasz brame starym kluczem.")
                    target_node.locked = False
                else:
                    print("Brama jest zamknieta. Potrzebujesz klucza.")
                    return

            self.player.current_room = target_node
            if random.randint(1, 5) == 1:
                hazard_dmg = random.randint(1, 3)
                self.player.take_damage(hazard_dmg)
                print("Wpadles w pulapke!")
                print("Tracisz", hazard_dmg, "hp.")
        else:
            print("Nie mozesz tam isc.")

    def download_item(self, item_id):
        active_node = self.player.current_room
        for existing_item in active_node.items:
            if existing_item.name == item_id:
                self.player.add_item(existing_item)
                active_node.items.remove(existing_item)
                print("Zebrano:", existing_item.name)
                if existing_item.name == "klejnot":
                    print("Klejnot jest cieply, jakby pamietal dawna magie.")
                return
        print("Nie ma takiego przedmiotu.")

    def trigger_combat(self):
        active_node = self.player.current_room
        target_adversary = active_node.enemy

        if target_adversary is None or not target_adversary.alive:
            print("Nie ma przeciwnika.")
            return

        attack_power = random.randint(2, 6)
        for equipment in self.player.inventory:
            if equipment.damage > 0:
                attack_power += equipment.damage

        if self.player_has_token("amulet"):
            attack_power += 1

        target_adversary.take_damage(attack_power)
        print("Zadajesz", attack_power, "obrazen.")

        if not target_adversary.alive:
            print("Pokonales:", target_adversary.name)
            self.player.gold += target_adversary.gold
            print("Zdobywasz", target_adversary.gold, "zlota.")
            self.player.process_xp(target_adversary.exp)

            if target_adversary.name == "smok":
                print("\nSmok pada na kamienna posadzke, a ogien w sali powoli gasnie.")
                if self.player_has_token("klejnot"):
                    print("Masz legendarny klejnot!")
                    print("ZOSTALES BOHATEREM KROLESTWA!")
                else:
                    print("Pokonales smoka, ale nie zabrales skarbu.")
                self.running = False
            return

        received_dmg = target_adversary.execute_attack()
        if self.player_has_token("amulet") and received_dmg > 1:
            received_dmg -= 1

        if self.player.defense > 0 and received_dmg > 1:
            received_dmg -= self.player.defense
            if received_dmg < 1:
                received_dmg = 1

        self.player.take_damage(received_dmg)
        print(target_adversary.name, "zadaje ci", received_dmg, "obrazen.")

    def deploy_item(self, item_id):
        for slot in self.player.inventory:
            if slot.name == item_id:
                if slot.heal > 0:
                    self.player.heal(slot.heal)
                    print("Odzyskano", slot.heal, "hp.")
                    self.player.inventory.remove(slot)
                    return
                print("Tego przedmiotu nie da sie uzyc w ten sposob.")
                return
        print("Nie masz takiego przedmiotu.")

    def analyze_target(self, item_id):
        for obj in self.player.inventory:
            if obj.name == item_id:
                print(obj.name + ":", obj.description)
                return
        for obj in self.player.current_room.items:
            if obj.name == item_id:
                print(obj.name + ":", obj.description)
                return
        print("Nie widzisz takiego przedmiotu.")

    def recharge_system(self):
        if self.player.current_room.name != "Wioska":
            print("Odpoczac mozesz tylko w wiosce.")
            return
        if self.player.rested:
            print("Juz odpoczywales. Nie ma czasu do stracenia.")
            return
        self.player.heal(10)
        self.player.rested = True
        print("Odpoczywasz przy ogniu i odzyskujesz sily.")
        print("Zdrowie:", self.player.health, "/", self.player.max_health)

    def query_npc(self):
        node_id = self.player.current_room.name
        if node_id == "Wioska":
            print("Starzec mowi: Klucz do bramy smoka ukryto w skarbcu.")
            print("Dodaje: Kapliczka nad rzeka moze dac ci przewage w walce.")
        elif node_id == "Chata drwala":
            print("Na stole lezy kartka: Kto idzie pod gore, niech szuka zelaza.")
        elif node_id == "Kapliczka":
            print("Slyszysz cichy glos: Odwaga bez rozumu szybko sie konczy.")
        else:
            print("Nie ma tu nikogo do rozmowy.")

    def view_status(self):
        print("\n====== STATUS ======")
        print("Zdrowie:", self.player.health, "/", self.player.max_health)
        print("Poziom:", self.player.level)
        print("EXP:", self.player.exp, "/ 10")
        print("Zloto:", self.player.gold)
        print("Lokacja:", self.player.current_room.name)
        print("====================")

    def access_market(self):
        if self.player.current_room.name != "Wioska":
            print("Sklep jest tylko w wiosce.")
            return
        self.market_terminal.display_stock()
        input_choice = input("> ")
        self.market_terminal.execute_purchase(input_choice, self.player)

    def display_network_map(self):
        print("""                     I@!Północ!@I
MAPA:
                                 Skarbiec - Brama Smoka - Sala Smoka
                                    |
  I@!Zachód!@ I     Chata drwala - Las - Jaskinia - Kapliczka             I@!wschód!@I
                                    |                   |
                                  Wioska       -     Rzeka
                                
                                I@!południe!@I             """)

    def read_archive_log(self, text_digit):
        if not text_digit:
            print("\nDostepne rozdzialy kroniki:")
            for index, segment in enumerate(STORY_CHAPTERS, 1):
                print(f"{index} - {segment[0]}")
            print("Wpisz: kronika [numer]")
            return

        if not text_digit.isdigit():
            print("Podaj numer rozdzialu, na przyklad: kronika 1")
            return

        parsed_int = int(text_digit)
        if parsed_int < 1 or parsed_int > len(STORY_CHAPTERS):
            print("Nie ma takiego rozdzialu.")
            return

        log_chapter = STORY_CHAPTERS[parsed_int - 1]
        print("\n====== " + log_chapter[0] + " ======")
        for log_line in log_chapter[1:]:
            print(log_line)
        print("==============================")

        self.chronicle_read += 1
        if self.chronicle_read >= 3:
            self.player.add_achievement("Czytelnik kronik")

    def intercept_rumor(self):
        selected_rumor = TRAVEL_RUMORS[self.rumor_index]
        self.rumor_index = (self.rumor_index + 1) % len(TRAVEL_RUMORS)
        print("\nPlotka:")
        print(selected_rumor)
        self.player.add_note(selected_rumor)

    def scan_sector(self):
        node_name = self.player.current_room.name
        print("\nRozgladasz sie dokladniej.")

        if node_name in ROOM_DETAILS:
            for piece in ROOM_DETAILS[node_name]:
                print("-", piece)

        item_discovered = False

        if node_name == "Wioska":
            if not self.village_helped:
                print("Widzisz ludzi, ktorzy potrzebuja pomocy przy studni.")
            else:
                print("Studnia jest juz oczyszczona, a ludzie patrza na ciebie z wdziecznoscia.")
        elif node_name == "Las":
            if random.randint(1, 2) == 1:
                self.player.herbs += 1
                item_discovered = True
                print("Znajdujesz ziele ukryte pod korzeniem.")
        elif node_name == "Rzeka":
            if not self.river_blessed:
                print("Mozesz sprobowac uspokoic miejsce komenda 'pomoz'.")
            else:
                print("Rzeka plynie spokojniej niz wczesniej.")
        elif node_name == "Jaskinia":
            if self.secret_counter == 0:
                self.secret_counter += 1
                self.player.gold += 4
                item_discovered = True
                print("Za kamieniem znajdujesz mala sakiewke z 4 sztukami zlota.")
                self.player.add_achievement("Poszukiwacz sekretow")
            else:
                print("Nie znajdujesz nic nowego.")
        elif node_name == "Skarbiec":
            if self.player_has_token("klucz"):
                print("Najwazniejszy przedmiot ze skarbca masz juz przy sobie.")
            else:
                print("Czujesz, ze klucz jest gdzies blisko.")
        elif node_name == "Sala Smoka":
            if self.player_has_token("klejnot"):
                print("Miejsce po klejnocie pulsuje slabym swiatlem.")
            else:
                print("Klejnot lezy na kamiennym podwyzszeniu.")

        if item_discovered:
            self.player.add_note("W lokacji " + node_name + " znaleziono cos przydatnego.")

    def harvest_data_fragments(self):
        node_name = self.player.current_room.name
        if node_name not in ["Las", "Rzeka", "Kapliczka"]:
            print("Tutaj nie ma dobrych miejsc na zbieranie ziol.")
            return

        dice_roll = random.randint(1, 6)
        if dice_roll <= 3:
            self.player.herbs += 1
            print("Zebrano ziele. Masz teraz:", self.player.herbs)
            if self.player.herbs >= 3:
                self.player.add_achievement("Zbieracz ziol")
        elif dice_roll == 4:
            self.player.gold += 1
            print("Zamiast ziol znajdujesz 1 sztuke zlota.")
        else:
            print("Szukasz chwile, ale nic nie znajdujesz.")

    def inspect_subroutines(self, query_id):
        if not query_id:
            print("\n====== ZADANIA ======")
            for name in QUEST_HINTS:
                print("-", name)
            print("Wpisz: zadania [nazwa], na przyklad: zadania klucz")
            print("=====================")
            return

        if query_id not in QUEST_HINTS:
            print("Nie znam takiego zadania.")
            return

        print("\nZadanie:", query_id)
        for point in QUEST_HINTS[query_id]:
            print("-", point)
        self.player.add_note("Sprawdzono zadanie: " + query_id)

    def optimize_neuromods(self):
        if self.player.current_room.name != "Wioska":
            print("Trenowac mozesz tylko w wiosce.")
            return
        if self.player.gold < 3:
            print("Trening kosztuje 3 zlota.")
            return
        if self.player.training >= 3:
            print("Nauczyciel mowi: Wystarczy. Teraz sprawdz sie w drodze.")
            return

        self.player.gold -= 3
        self.player.training += 1

        if self.player.training == 1:
            self.player.max_health += 2
            self.player.health += 2
            print("Uczysz sie lepiej trzymac garde. Maksymalne zdrowie +2.")
        elif self.player.training == 2:
            self.player.defense += 1
            print("Uczysz sie unikow. Obrazenia od wrogow beda czasem mniejsze.")
        else:
            self.player.max_health += 3
            self.player.health += 3
            print("Ostatni trening wzmacnia twoja wytrzymalosc. Maksymalne zdrowie +3.")
            self.player.add_achievement("Uczen trenera")

    def assist_node(self):
        node_name = self.player.current_room.name
        if node_name == "Wioska":
            if self.village_helped:
                print("Pomogles juz wiosce. Ludzie wciaz ci dziekuja.")
                return
            self.village_helped = True
            self.player.reputation += 2
            self.player.gold += 3
            self.player.add_item(Item("mikstura", "Leczy 5 hp", heal=5, price=5))
            self.player.add_note("Wioska pamieta twoja pomoc przy studni.")
            self.player.add_achievement("Przyjaciel wioski")
            print("Pomagasz oczyscic studnie z kamieni i popiolu.")
            print("Mieszkancy daja ci 3 zlota oraz miksture.")
            return

        if node_name == "Rzeka":
            if self.river_blessed:
                print("Rzeka jest juz spokojniejsza.")
                return
            self.river_blessed = True
            self.player.reputation += 1
            self.player.heal(3)
            self.player.add_note("Uspokojono miejsce przy rzece.")
            print("Ustawiasz przewrocone kamienie i zabierasz z brzegu zlamana bron.")
            print("Rzeka jakby cichnie. Odzyskujesz 3 hp.")
            return

        if node_name == "Kapliczka":
            if self.player_has_token("amulet"):
                self.player.heal(2)
                print("Krotko modlisz sie przy kapliczce. Odzyskujesz 2 hp.")
            else:
                print("Czujesz, ze powinienes zabrac amulet i niesc go dalej.")
            return

        print("Tutaj nie widzisz, jak moglbys pomoc.")

    def get_time_metrics(self):
        print("\n====== CZAS ======")
        print("Dzien:", self.clock.day)
        print("Pogoda:", self.clock.weather)
        print("Reputacja:", self.player.reputation)
        print("Ziola:", self.player.herbs)
        print("==================")

    def suspend_thread(self):
        if self.player.current_room.enemy and self.player.current_room.enemy.alive:
            print("Nie ma czasu czekac, gdy przeciwnik stoi przed toba.")
            return

        self.clock.advance_cycle()
        print("Mija troche czasu.")
        print("Nowa pogoda:", self.clock.weather)

        if self.clock.weather == "deszcz":
            self.player.heal(1)
            print("Chlodny deszcz pomaga ci odetchnac. Odzyskujesz 1 hp.")
        elif self.clock.weather == "dym":
            self.player.take_damage(1)
            print("Dym z gory drazni gardlo. Tracisz 1 hp.")

    def player_has_token(self, token_name):
        return any(x.name == token_name for x in self.player.inventory)

    def terminate_session(self):
        self.running = False



