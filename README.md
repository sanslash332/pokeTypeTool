# Herramienta de Efectividad de Tipos de Pokémon

Esta es una herramienta de línea de comandos (CLI) escrita en Python para analizar las efectividades y matchups de los tipos de Pokémon. Permite a los usuarios consultar las debilidades, resistencias e inmunidades de tipos existentes, así como generar y analizar combinaciones de tipos hipotéticas.

## Características

- Analiza tipos individuales o múltiples.
- Genera Pokémon hipotéticos con cualquier combinación de tipos (¡incluso los 18 a la vez!).
- Múltiples formatos de salida: texto simple, CSV y JSON.
- Opción para explicar detalladamente el porqué de cada interacción en las combinaciones generadas.

## Uso

La estructura general del comando es:

`python3 poke_type_tool.py [OPCIONES GLOBALES] [COMANDO] [ARGUMENTOS]`

### Comandos

#### `show`

Muestra el análisis defensivo de uno o más tipos existentes. Para cada tipo, listará sus debilidades, resistencias e inmunidades.

- **Mostrar la tabla de tipos completa:**
  ```bash
  python3 poke_type_tool.py show
  ```

- **Analizar un solo tipo:**
  ```bash
  python3 poke_type_tool.py show water
  ```

- **Analizar varios tipos individualmente:**
  ```bash
  python3 poke_type_tool.py show fire grass
  ```

- **Analizar todos los tipos individualmente con el flag `--all`:**
  ```bash
  python3 poke_type_tool.py show --all
  ```

#### `generate`

Analiza una combinación de tipos hipotética como si fuera un solo Pokémon, calculando sus interacciones defensivas resultantes.

- **Generar un Pokémon de dos tipos:**
  ```bash
  python3 poke_type_tool.py generate steel fairy
  ```

- **Generar un Pokémon con todos los tipos:**
  ```bash
  python3 poke_type_tool.py generate --all
  ```

### Opciones (Flags)

#### Opciones Globales

Estas opciones deben colocarse antes del comando (`show` o `generate`).

- **`-h, --help`**: Muestra el mensaje de ayuda detallado.
- **`-f, --format [FORMATO]`**: Define el formato de la salida.
  - `simple`: (Por defecto) Texto plano fácil de leer.
  - `csv`: Valores separados por comas con multiplicadores y texto de efectividad.
  - `csv-numeric`: CSV solo con multiplicadores numéricos.
  - `json-text`: Formato JSON con descripciones textuales.
  - `json-numeric`: Formato JSON con multiplicadores numéricos.

  *Ejemplo:*
  ```bash
  python3 poke_type_tool.py --format json-numeric generate ground water
  ```

#### Opciones de Comando

Estas opciones se aplican a un comando específico.

- **`--vs [TIPO_ATACANTE]...`**: (Para `show` y `generate`) Filtra el análisis para mostrar la efectividad solo contra los tipos atacantes especificados.
  
  *Ejemplo:*
  ```bash
  python3 poke_type_tool.py show water --vs fire grass
  ```

- **`--all`**: (Para `show` y `generate`) Selecciona los 18 tipos para el comando, ya sea para analizarlos individualmente (`show`) o para combinarlos (`generate`).

- **`--explain`**: (Solo para `generate` con `--format simple`) Muestra una explicación detallada de por qué se produce cada interacción (debilidad, resistencia o inmunidad).

  *Ejemplo:*
  ```bash
  python3 poke_type_tool.py generate ground water --explain
  ```
