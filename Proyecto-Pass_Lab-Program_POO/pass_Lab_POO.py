import hashlib
import time
import random
import string
import matplotlib.pyplot as plt
import csv


# ─────────────────────────────────────────────
#  Clase 1: Generador de contraseñas y hashes
# ─────────────────────────────────────────────
class PasswordGenerator:
    """Genera contraseñas de prueba (débiles y fuertes) y sus hashes SHA-256."""

    WEAK_PASSWORDS = [
        # Palabras mexicanas simples
        "guadalajara", "monterrey", "chilango", "chingon",
        # Nombres propios comunes en Mexico
        "lupita123", "juanito1", "chema2024", "paquito",
        # Equipos / cultura popular mexicana
        "america101", "chivas2024", "tigres7", "pumas99",
        # Numeros con palabras faciles
        "mexico123", "azteca99", "jalisco1", "oaxaca22",
        # Patrones tipo teclado / simples con numeros
        "qwerty123", "abc1234", "pass2024", "admin123",
        # Fechas tipicas vulnerables
        "enero2024", "navidad1", "septiembre16",
    ]

    def __init__(self, total: int = 100, weak_count: int = 5):
        self.total = total
        self.weak_count = weak_count
        self.passwords: list[tuple[str, str]] = []   # [(usuario, contraseña)]

    @staticmethod
    def hash_password(password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def generate(self) -> list[tuple[str, str]]:
        hash_set: set[str] = set()
        self.passwords = []

        for i in range(self.total):
            user = f"user{i + 1}"

            if i < self.weak_count:
                pwd = self.WEAK_PASSWORDS[i]
            elif i < 50:
                length = random.randint(4, 7)
                pwd = self._unique_password(
                    lambda: ''.join(random.choices(string.ascii_lowercase, k=length)),
                    hash_set,
                )
            else:
                length = random.randint(8, 12)
                charset = string.ascii_letters + string.digits + "!@#$%"
                pwd = self._unique_password(
                    lambda: ''.join(random.choices(charset, k=length)),
                    hash_set,
                )

            hash_set.add(self.hash_password(pwd))
            self.passwords.append((user, pwd))

        return self.passwords

    @staticmethod
    def _unique_password(generator, hash_set: set) -> str:
        while True:
            pwd = generator()
            if hashlib.sha256(pwd.encode()).hexdigest() not in hash_set:
                return pwd

    def save(self, plain_file: str = "contraseñas.txt",
             hashed_file: str = "contraseñas_hash.txt") -> None:
        with open(plain_file, "w", encoding="utf-8") as f:
            for user, pwd in self.passwords:
                f.write(f"{user}:{pwd}\n")

        with open(hashed_file, "w", encoding="utf-8") as f:
            for user, pwd in self.passwords:
                f.write(f"{user}:{self.hash_password(pwd)}\n")

        print(f"  -> Contraseñas guardadas en '{plain_file}' y '{hashed_file}'")


# ─────────────────────────────────────────────
#  Clase 2: Generador de diccionario
# ─────────────────────────────────────────────
class DictionaryGenerator:
    """Genera un archivo de diccionario con palabras comuness."""

    COMMON_WORDS = [
        # Ciudades y lugares mexicanos
        "guadalajara", "monterrey", "chilango", "jalisco1", "oaxaca22",
        # Nombres con numeros
        "lupita123", "juanito1", "chema2024", "paquito", "azteca99",
        # Futbol mexicano
        "america101", "chivas2024", "tigres7", "pumas99",
        # Cultura / frases mexicanas
        "chingon", "mexico123", "septiembre16", "navidad1",
        # Patrones comunes
        "qwerty123", "abc1234", "pass2024", "admin123", "enero2024",
        # Palabras simples con variantes numericas
        "sol123", "luna456", "cielo99", "tierra1", "fuego22",
        "noche13", "dia2024", "mar321", "rio777", "casa000",
    ]

    def __init__(self, repeats: int = 10):
        self.repeats = repeats

    def save(self, filename: str = "diccionario.txt") -> None:
        with open(filename, "w", encoding="utf-8") as f:
            for word in self.COMMON_WORDS * self.repeats:
                f.write(word + "\n")
        print(f"  -> Diccionario guardado en '{filename}'")


# ─────────────────────────────────────────────
#  Clase 3: Motor de ataque de diccionario
# ─────────────────────────────────────────────
class DictionaryAttack:
    """Ejecuta un ataque de diccionario sobre un archivo de hashes."""

    def __init__(self, hashed_file: str = "contraseñas_hash.txt",
                 dict_file: str = "diccionario.txt"):
        self.hashed_file = hashed_file
        self.dict_file = dict_file
        self.cracked: list[tuple[str, str]] = []   # [(usuario, contraseña)]
        self.elapsed_time: float = 0.0

    @staticmethod
    def _hash(password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def run(self) -> list[tuple[str, str]]:
        start = time.time()

        with open(self.hashed_file, encoding="utf-8") as f:
            targets = {
                line.split(":")[0]: line.strip().split(":")[1]
                for line in f
            }

        with open(self.dict_file, encoding="utf-8") as f:
            for word in f:
                word = word.strip()
                word_hash = self._hash(word)
                for user, pwd_hash in list(targets.items()):
                    if word_hash == pwd_hash:
                        self.cracked.append((user, word))
                        del targets[user]

        self.elapsed_time = time.time() - start
        return self.cracked

    def summary(self) -> str:
        return (
            f"Contraseñas recuperadas : {len(self.cracked)}\n"
            f"Tiempo de ejecución     : {self.elapsed_time:.4f} s"
        )


# ─────────────────────────────────────────────
#  Clase 4: Generador de visualizaciones
# ─────────────────────────────────────────────
class ReportVisualizer:
    """Genera gráficos a partir de los resultados del ataque."""

    def __init__(self, cracked: list[tuple[str, str]], total: int = 100):
        self.cracked = cracked
        self.total = total
        self.saved_files: list[str] = []

    def plot_bar(self, filename: str = "cracked_passwords_bar.png") -> None:
        recovered = len(self.cracked)
        not_recovered = self.total - recovered

        plt.figure(figsize=(8, 6))
        plt.bar(
            ["Recuperadas", "No recuperadas"],
            [recovered, not_recovered],
            color=["#1f77b4", "#ff7f0e"],
        )
        plt.title("Contraseñas Recuperadas vs. No Recuperadas", fontsize=14)
        plt.ylabel("Cantidad", fontsize=12)
        plt.grid(axis="y", linestyle="--", alpha=0.7)
        plt.savefig(filename)
        plt.close()
        self.saved_files.append(filename)
        print(f"  -> Gráfico de barras guardado en '{filename}'")

    def plot_pie(self, filename: str = "password_length_pie.png") -> None:
        if not self.cracked:
            print("  -> Sin contraseñas recuperadas; se omite gráfico circular.")
            return

        weak = sum(1 for _, pwd in self.cracked if len(pwd) < 8)
        strong = len(self.cracked) - weak

        plt.figure(figsize=(8, 6))
        plt.pie(
            [weak, strong],
            labels=["Débiles (< 8 caracteres)", "Fuertes (≥ 8 caracteres)"],
            colors=["#ff9999", "#66b3ff"],
            autopct="%1.1f%%",
            startangle=90,
            textprops={"fontsize": 12},
        )
        plt.title("Distribucion de contraseñas recuperadas por longitud", fontsize=14)
        plt.savefig(filename)
        plt.close()
        self.saved_files.append(filename)
        print(f"  -> Gráfico circular guardado en '{filename}'")

    def plot_histogram(self, filename: str = "password_length_histogram.png") -> None:
        if not self.cracked:
            print("  -> Sin contraseñas recuperadas; se omite histograma.")
            return

        lengths = [len(pwd) for _, pwd in self.cracked]
        plt.figure(figsize=(8, 6))
        plt.hist(lengths, bins=range(4, 13), color="#2ca02c", edgecolor="black")
        plt.title("Histograma de longitudes de contraseñas recuperadas", fontsize=14)
        plt.xlabel("Longitud de contraseña", fontsize=12)
        plt.ylabel("Frecuencia", fontsize=12)
        plt.grid(axis="y", linestyle="--", alpha=0.7)
        plt.savefig(filename)
        plt.close()
        self.saved_files.append(filename)
        print(f"  -> Histograma guardado en '{filename}'")

    def generate_all(self) -> None:
        self.plot_bar()
        self.plot_pie()
        self.plot_histogram()


# ─────────────────────────────────────────────
#  Clase 5: Generador de reportes y recomendaciones
# ─────────────────────────────────────────────
class ReportGenerator:
    """Produce archivos de texto y CSV con recomendaciones de seguridad."""

    def __init__(self, cracked: list[tuple[str, str]], elapsed: float):
        self.cracked = cracked
        self.elapsed = elapsed

    # Pool de recomendaciones variadas para asignar sin repetir
    _REC_POOL = [
        "Evita usar tu nombre, ciudad o fecha de nacimiento en la contraseña.",
        "Usa una frase larga como: “miperrosellama$ramon2016” — fácil de recordar, difícil de crackear.",
        "Activa la autenticación en dos pasos (2FA) en tus cuentas importantes.",
        "No reutilices la misma contraseña en múltiples sitios.",
        "Usa un gestor de contraseñas (como bitwarden o keePass) para generar y guardar claves seguras.",
        "Cambia tu contraseña cada 6 meses, especialmente en cuentas bancarias.",
        "Evita secuencias de teclado predecibles como 'qwerty', '12345' o 'asdfgh'.",
        "Combina al menos 3 tipos de caracteres: mayúsculas, números y símbolos (!@#$%).",
        "Una contraseña segura tiene mínimo 12 caracteres; apunta a 16 o más.",
        "Evita palabras del diccionario completas, incluso en español o con sustituciones obvias (a->@, e->3).",
        "No uses datos personales públicos: equipos favoritos, nombres de mascotas o apodos.",
        "Verifica si tu correo fue filtrado en https://haveibeenpwned.com",
        "Las contraseñas con años recientes (2023, 2024) son predecibles; evítalas.",
        "Mezcla idiomas en tu contraseña: 'keyAmarilla#77' es más fuerte que una sola palabra.",
        "Si sospechas que tu cuenta fue comprometida, cambia la contraseña de inmediato.",
    ]

    def _recommendation(self, pwd: str, used: set) -> str:
        lines = []
        if len(pwd) < 8:
            lines.append("  La contraseña tiene menos de 8 caracteres — muy fácil de crackear por fuerza bruta.")
        # Elegir recomendaciones que no hayan sido usadas aun
        disponibles = [r for r in self._REC_POOL if r not in used]
        # Tomar 2 recomendaciones unicas
        elegidas = random.sample(disponibles, min(2, len(disponibles)))
        for r in elegidas:
            used.add(r)
            lines.append(f"  • {r}")
        return "\n".join(lines) + "\n"

    def save_txt(self, filename: str = "resultados.txt",
                 graph_files: list[str] | None = None) -> None:
        graph_files = graph_files or []
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"Contraseñas recuperadas : {len(self.cracked)}\n")
            f.write(f"Tiempo de ejecución     : {self.elapsed:.4f} s\n\n")

            if graph_files:
                f.write("Archivos de visualización generados:\n")
                for gf in graph_files:
                    f.write(f"  {gf}\n")
                f.write("\n")

            f.write("Recomendaciones por usuario:\n")
            f.write("-" * 40 + "\n")
            used_recs: set = set()
            for user, pwd in self.cracked:
                f.write(f"Usuario : {user}  |  Contraseña : {pwd}\n")
                f.write(self._recommendation(pwd, used_recs))
                f.write("\n")
        print(f"  -> Reporte de texto guardado en '{filename}'")

    def save_csv(self, filename: str = "cracked_passwords.csv") -> None:
        with open(filename, "w", newline="", encoding="utf-8-sig") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Usuario", "Contrasena Recuperada", "Longitud", "Recomendacion"])
            csv_tips = [
                "Agregar simbolos especiales",
                "Usar frase larga como clave",
                "Activar 2FA en la cuenta",
                "No reutilizar en otros sitios",
                "Usar gestor de contrasenas",
                "Cambiar cada 6 meses",
                "Evitar datos personales",
                "Minimo 12 caracteres",
            ]
            for idx, (user, pwd) in enumerate(self.cracked):
                tip = csv_tips[idx % len(csv_tips)]
                if len(pwd) < 8:
                    tip = "Urgente: menos de 8 chars " + tip
                writer.writerow([user, pwd, len(pwd), tip])
        print(f"  -> CSV guardado en '{filename}'")


# ─────────────────────────────────────────────
#  Clase 6: Orquestador / controlador principal
# ─────────────────────────────────────────────
class PasswordAudit:
    """
    Coordina todo el flujo del laboratorio de seguridad:
      1. Generar contraseñas y diccionario
      2. Ejecutar el ataque de diccionario
      3. Visualizar resultados
      4. Exportar reportes
    """

    def __init__(self,
                 plain_file: str = "contraseñas.txt",
                 hashed_file: str = "contraseñas_hash.txt",
                 dict_file: str = "diccionario.txt",
                 results_file: str = "resultados.txt",
                 csv_file: str = "cracked_passwords.csv"):
        self.plain_file = plain_file
        self.hashed_file = hashed_file
        self.dict_file = dict_file
        self.results_file = results_file
        self.csv_file = csv_file

    def run(self) -> None:
        print("\n-/ Laboratorio de seguridad de contraseñas (Integracion de POO) /-\n")

        # Paso 1 – Generar datos de prueba
        print("[1/4] Generando contraseñas de prueba...")
        generator = PasswordGenerator()
        generator.generate()
        generator.save(self.plain_file, self.hashed_file)

        print("[2/4] Generando diccionario...")
        DictionaryGenerator().save(self.dict_file)

        # Paso 2 – Ataque de diccionario
        print("[3/4] Ejecutando ataque de diccionario...")
        attack = DictionaryAttack(self.hashed_file, self.dict_file)
        cracked = attack.run()
        print(f"      {attack.summary()}")

        # Paso 3 – Visualizaciones
        print("[4/4] Generando visualizaciones y reportes...")
        visualizer = ReportVisualizer(cracked, total=generator.total)
        visualizer.generate_all()

        # Paso 4 – Reportes
        reporter = ReportGenerator(cracked, attack.elapsed_time)
        reporter.save_txt(self.results_file, visualizer.saved_files)
        reporter.save_csv(self.csv_file)

        print("\n | Proceso completado exitosamente. |")


# ─────────────────────────────────────────────
#  Punto de entrada
# ─────────────────────────────────────────────
if __name__ == "__main__":
    PasswordAudit().run()