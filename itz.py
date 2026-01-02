import random
import time
import json
import os

#файлы для хранения данных
USERS_FILE = "users.json"
ARTIFACTS_FILE = "artifacts.json"

#загрузка пользователей из файла
def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

#сохранение пользователей в файл
def save_users(users):
    #записываем словарь users в файл в читаемом виде (indent=2 — отступы, ensure_ascii=False — поддержка кириллицы)
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

#загрузка артефактов из файла
def load_artifacts():
    if os.path.exists(ARTIFACTS_FILE):
        with open(ARTIFACTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    #если файла нет — возвращаем словарь с двумя пустыми списками.
    return {"start": [], "skelet": []}

#сохранение артефактов в файл
def save_artifacts(artifacts):
    with open(ARTIFACTS_FILE, "w", encoding="utf-8") as f:
        json.dump(artifacts, f, ensure_ascii=False, indent=2)

#создание стартовых артефактов
def create_start_artifacts():
    return [
        "🗡️ Меч воительницы Мулан",
        "🛡️ Щит Железного дровосека",
        "🪈 Дудочка крысолова",
        "💍 Золотой перстень спящей красавицы",
        "👑 Корона Черной королевы",
        "🏹 Лук Мериды",
        "🧭 Компас Белого кролика",
        "🍌 Банан миньонов"
    ]

#создание артефактов босса
def create_skelet_artifacts():
    return [
        "🧿 Запасной глаз бабы Яги",
        "🕶️ Очки Горгоны",
        "🥀 Волшебная роза Чудовища",
        "📜 Книга ядов",
        "⚔️ Игла колесницы",
        "🪓 Боевой топор Ворчуна",
    ]


class Player:
    def __init__(self, name, hp=100):
        self.name = name
        self.hp = hp
        self.max_hp = hp
        self.inventory = []
        self.visited_locations = set() #множество автоматически убирает дубликаты
        self.locations = []

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0

    def heal(self, amount):
        self.hp += amount
        if self.hp > self.max_hp:
            self.hp = self.max_hp

    def add_artifact(self, artifact):
        self.inventory.append(artifact)

    def lose_random_artifact(self):
        if self.inventory:
            lost = random.choice(self.inventory)
            self.inventory.remove(lost)
            print(f"💔 {self.name} потерял {lost}!")
            return lost
        return None

    @property
    def is_alive(self):
        return self.hp > 0

#это типо класс Кощей
class Skeleton:
    def __init__(self, name, hp=50):
        self.name = name
        self.hp = hp
        self.max_hp = hp

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0

    @property
    def is_alive(self):
        return self.hp > 0

#система входа и регистрации
def login_system():
    users = load_users()
    while True:
        print("\n=== СИСТЕМА ВХОДА ===")
        print("1. Войти")
        print("2. Зарегистрироваться")
        print("3. Выйти")

        choice = input("Выберите действие: ")
        if choice == "1":
            login = input("Логин: ")
            password = input("Пароль: ")
            #простая проверка: логин есть в словаре и пароль совпадает
            if login in users and users[login] == password:
                print(f"\n✅ Добро пожаловать, {login}!")
                return login
            else:
                print("❌ Неверный логин или пароль!")

        elif choice == "2":
            login = input("Придумайте логин: ")

            if login in users:
                print("❌ Такой логин уже существует!")
                continue

            password = input("Придумайте пароль: ")
            users[login] = password
            save_users(users)

            print("✅ Регистрация успешна!")
            return login

        elif choice == "3":
            print("До свидания!")
            exit()
        else:
            print("❌ Неверный выбор!")


def choose_starting_artifacts(player, start_artifacts):
    print("\n=== ВЫБЕРИТЕ 2 СТАРТОВЫХ АРТЕФАКТА ===")

    if len(start_artifacts) < 2:
        print("❌ Недостаточно артефактов!")
        return False
    #выбираем артефакты по очереди
    for i in range(2):
        print(f"\nВыбор артефакта №{i + 1}:")
        for idx, artifact in enumerate(start_artifacts, 1):
            print(f"{idx}. {artifact}")

        while True:
            try:
                choice = int(input(f"Выберите артефакт (1-{len(start_artifacts)}): "))
                if 1 <= choice <= len(start_artifacts):
                    artifact = start_artifacts.pop(choice - 1) #pop удаляет и возвращает элемент
                    player.add_artifact(artifact)
                    print(f"✅ Вы выбрали: {artifact}")
                    break
                else:
                    print(f"❌ Введите число от 1 до {len(start_artifacts)}")
            except ValueError:
                print("❌ Пожалуйста, введите число!")

    print("\n=== ВАШИ СТАРТОВЫЕ АРТЕФАКТЫ ===")
    for artifact in player.inventory:
        print(f"• {artifact}")

    return True

#корректный ввод от игрока
def get_valid_input(prompt, valid_options):
    while True:
        choice = input(prompt).lower().strip()
        if choice in valid_options:
            return choice
        print(f"❗ Допустимые варианты: {', '.join(valid_options)}")


def location_izbushka(player, start_artifacts, skelet_artifacts):
    print("\n=== ИЗБУШКА БЕЛОСНЕЖКИ ===")
    print("Вы видите Умника, который сидит за маленьким столом. Он предлагает вам отгадать простую загадку")

    player.visited_locations.add("Избушка")
    player.locations.append("Избушка")

    choice = get_valid_input("Отгадать загадку? (да/нет): ", ["да", "нет"])

    if choice == "да":
        print("«Весит груша, нельзя скушать»")
        answer = input("Ваш ответ: ").lower().strip()

        if answer in ["лампа", "лампочка"]:
            print("✅ Правильно!")
            if start_artifacts:
                artifact = random.choice(start_artifacts)
                player.add_artifact(artifact)
                start_artifacts.remove(artifact) #убираем из доступных
                print(f"🎁 Вы получаете: {artifact}")
            else:
                print("💔 Артефактов нет!")
        else:
            print("❌ Неправильно! Гном угощает вас яблоком, чтобы вы не расстраивались")
            player.take_damage(5)
            print(f"🍎 -5 HP! За вашу глупость гном дает вам отравленное яблоко. Осталось: {player.hp}")
            retry = get_valid_input("\nПопробовать отгадать еще раз? (да/нет): ", ["да", "нет"])
            if retry == "да":
                answer2 = input("Ваш второй ответ: ").lower().strip()
                if answer2 in ["лампа", "лампочка"]:
                    print("\n✅ Теперь правильно! Гном дает вам второй шанс.")
                    if start_artifacts:
                        artifact = random.choice(start_artifacts)
                        artifact_short = player.add_artifact(artifact)
                        start_artifacts.remove(artifact)
                        print(f"🎁 Вы получаете: {artifact_short}")
                else:
                    print("\n❌ Снова неправильно! Гном выгоняет вас.")
                    player.take_damage(3)
                    print(f"💢 Гном кидает в вас обычное яблоко и вы получаете 3 урона! ❤️ Осталось HP: {player.hp}")
    else:
        print("\nВы тихо идете обратно и выходите из избы.")

    return True


def location_castle(player, start_artifacts, skelet_artifacts):
    print("\n=== ЗАМОК СПЯЩЕЙ КРАСАВИЦЫ ===")
    print("Вы видите как на большом троне сидит Малефисента. Она предлагает сыграть в кости, чтобы спасти спящую красавицу.")

    player.visited_locations.add("Замок")
    player.locations.append("Замок")

    choice = get_valid_input("Сыграть? (да/нет): ", ["да", "нет"])

    if choice == "да":
        player_wins = 0
        malefisenta_wins = 0

        while player_wins < 2 and malefisenta_wins < 2:
            input("Бросить кубик... (нажмите enter)")
            player_roll = random.randint(1, 6)
            malefisenta_roll = random.randint(1, 6)

            print(f"Вы: {player_roll} | Малефисента: {malefisenta_roll}")

            if player_roll > malefisenta_roll:
                player_wins += 1
                print("✅ Вы выиграли раунд!")
            elif player_roll < malefisenta_roll:
                malefisenta_wins += 1
                print("❌ Малефисента выиграла раунд!")
            else:
                print("🤝 Ничья!")

        if player_wins == 2:
            print("🎉 Вы выиграли! Малефисента освобождает принцессу.")
            if start_artifacts:
                artifact = random.choice(start_artifacts)
                player.add_artifact(artifact)
                start_artifacts.remove(artifact)
                print(f"🎁 Аврора дарует вам артефакт. Вы получаете: {artifact}")
        else:
            print("💔 Вы проиграли!")
            lost = player.lose_random_artifact()
            if lost:
                skelet_artifacts.append(lost) #проигранннй артефакт переходит к босу
    else:
        print("Вы отказались и спокойно уходите из замка.")

    return True


def location_crossroads(player, start_artifacts, skelet_artifacts):
    print("\n=== ПЕРЕКРЕСТОК ===")
    print("1. 🏚️  Налево")
    print("2. 💀  Прямо")
    print("3. 🏰  Направо")

    while True:
        choice = get_valid_input("Куда пойдете? (налево/прямо/направо): ", ["налево", "прямо", "направо"])

        if choice == "налево":
            return location_izbushka(player, start_artifacts, skelet_artifacts), "izbushka"
        elif choice == "прямо":
            return True, "boss"
        elif choice == "направо":
            return location_castle(player, start_artifacts, skelet_artifacts), "castle"

#бой с боссом
def skeleton_battle(player, skelet_artifacts):
    skeleton = Skeleton("Кощей Бессмертный", hp=100)

    print("\n" + "=" * 40)
    print("⚔️ БИТВА С КОЩЕЕМ")
    print("=" * 40)

    print("💀 'Наконец-то достойный противник!'")
    print("💀 'Но хватит ли у тебя сил?'")

    round_num = 1

    while player.is_alive and skeleton.is_alive:
        print(f"\n——— РАУНД {round_num} ———")

        #ход игрока
        print(f"\n{player.name}, твой ход!")
        print(f"❤️ HP: {player.hp} | 🎒 Артефактов: {len(player.inventory)}")

        if player.inventory:
            print("\nТвои артефакты:")
            for i, artifact in enumerate(player.inventory, 1):
                print(f"{i}. {artifact}")

            try:
                choice = int(input(f"\nВыбери артефакт (1-{len(player.inventory)}): "))
                if 1 <= choice <= len(player.inventory):
                    artifact = player.inventory[choice - 1]
                    damage = random.randint(10, 25)
                    skeleton.take_damage(damage)
                    print(f"⚔️ {artifact} бьёт Кощея! -{damage} HP!")

                    #шанс 30% на крит удар
                    if random.random() < 0.3:
                        bonus = random.randint(5, 10)
                        skeleton.take_damage(bonus)
                        print(f"💥 Критический удар! +{bonus} урона!")

                else:
                    print("❌ Ты замешкался!")
            except Exception: #обрабатывает любую ошибку
                print("❌ Ты запутался!")
        else:
            print("❌ Нет артефактов...")
            damage = random.randint(5, 10)
            skeleton.take_damage(damage)
            print(f"👊 Бьешь кулаком! -{damage} HP!")

        #проверка победы
        if not skeleton.is_alive:
            print("\n" + "=" * 40)
            print("🎉 ПОБЕДА!")
            print("=" * 40)
            print("💀 Кощей повержен!")

            #получаете корону и все артефакты Кощея
            for artifact in skelet_artifacts:
                player.add_artifact(artifact)
                print(f"🎁 {artifact}")

            crown = "👑 Корона Повелителя"
            player.add_artifact(crown)
            print(f"✨ {crown} - твоя награда!")

            player.heal(30)
            print("💚 +30 HP за победу!")

            return True

        #ход Кощея
        print(f"\n💀 Ход Кощея!")

        if round_num % 3 == 0:
            print("💀 'Время для особой атаки!'")
            damage = random.randint(15, 25)
            player.take_damage(damage)
            print(f"☠️ Сильная атака! -{damage} HP!")
        else:
            damage = random.randint(8, 18)
            player.take_damage(damage)
            print(f"💀 Обычная атака -{damage} HP!")

        #статус
        print(f"\n❤️ Ты: {player.hp} | 💀 Кощей: {skeleton.hp}")
        if player.hp < 20:
            print("⚠️ Осторожно! Мало HP!")

        round_num += 1

    #поражение
    if not player.is_alive:
        print("\n" + "=" * 40)
        print("💀 ПОРАЖЕНИЕ")
        print("=" * 40)
        print("💀 Кощей победил...")

        #Кощей забирает все артефакты игрока
        if player.inventory:
            for artifact in player.inventory[:]:
                player.inventory.remove(artifact)
                skelet_artifacts.append(artifact)
                print(f"💔 Потерян: {artifact}")

        player.hp = 20
        print("💚 Ты очнулся с 20 HP...")

        return False

    return True


def start_game(player_name):
    #загружаем или создаем артефакты
    artifacts_data = load_artifacts()

    #для каждого игрока свои артефакты
    if player_name not in artifacts_data:
        artifacts_data[player_name] = {
            "start": create_start_artifacts(),
            "skelet": create_skelet_artifacts()
        }
    #делаем копии списков, чтобы не изменять оригинал в artifacts_data напрямую
    player_artifacts = artifacts_data[player_name]
    start_artifacts = player_artifacts["start"][:] #[:] создание копии списка
    skelet_artifacts = player_artifacts["skelet"][:]

    #создаем игрока
    player = Player(player_name)

    #выбор стартовых артефактов
    if not choose_starting_artifacts(player, start_artifacts):
        return False

    print(f"\nДобро пожаловать, {player_name}!")
    print("В глубинах леса Кощей Бессмертный собирает армию. Остановите его!")

    #игровой цикл
    while player.is_alive:
        print(f"\n❤️ HP: {player.hp} | 🎒 Артефакты: {len(player.inventory)}")

        success, result = location_crossroads(player, start_artifacts, skelet_artifacts)

        if not success:
            break

        if result == "boss":
            if skeleton_battle(player, skelet_artifacts):
                print("\n🎊 КОЩЕЙ ПОВЕРЖЕН! Сказочный лес спасен!")
                break
            else:
                print("\n💀 КОЩЕЙ ПОБЕДИЛ! Лес остался в его власти...")

                if player.hp > 0:
                    choice = get_valid_input("\nХотите вернуться на перекресток и подготовиться лучше? (да/нет): ",
                                             ["да", "нет"])
                    if choice == "да":
                        print("\nВы возвращаетесь на перекресток...")
                        time.sleep(1)
                        continue
                break
        else:
            print("\nВозвращаемся на перекресток...")
            time.sleep(1)

    #сохраняем обновленные списки артефактов (без тех, что взял игрок или которые перешли боссу)
    artifacts_data[player_name] = {
        "start": start_artifacts,
        "skelet": skelet_artifacts
    }
    save_artifacts(artifacts_data)

    print("\n" + "=" * 60)
    print("🎮 ИТОГИ СРАЖЕНИЯ")
    print("=" * 60)
    print(f"Игрок: {player.name}")
    print(f"Результат: {'🎉 ГЕРОЙ СКАЗОЧНОГО ЛЕСА' if player.is_alive else '💀 ЖЕРТВА КОЩЕЯ'}")
    print(f"❤️ Оставшееся HP: {player.hp}")
    print(f"💎 Собрано артефактов: {len(player.inventory)}")

    if player.inventory:
        print("\n📜 Ваша коллекция артефактов:")
        for i, artifact in enumerate(player.inventory, 1):
            print(f"{i:2}. {artifact}")

    choice = get_valid_input("\n🔄 Сыграть еще раз? (да/нет): ", ["да", "нет"])
    return choice == "да"


def main():
    print("=== 🕯️ЗАГАДОЧНЫЙ ЛЕС СКАЗАНИЙ🕯️ ===")

    #создаем файлы если его нет
    if not os.path.exists(ARTIFACTS_FILE):
        save_artifacts({})

    while True:
        player_name = login_system()

        replay = True
        while replay:
            replay = start_game(player_name)
            if replay:
                print("\n✨ НОВАЯ ИГРА!")

        choice = get_valid_input("\nСменить игрока или выйти? (сменить/выйти): ", ["сменить", "выйти"])
        if choice == "выйти":
            print("\nДо свидания!")
            break


if __name__ == "__main__":
    main()