# -*- coding: utf-8 -*-

import argparse
import json
from type_data import ALL_TYPES, TYPE_CHART

# --- Funciones de Lógica Principal ---

def multiplier_to_text(multiplier):
    """Convierte un multiplicador numérico a una descripción textual."""
    if multiplier > 1:
        return "debil"
    elif multiplier == 0:
        return "inmune"
    elif multiplier < 1 and multiplier > 0:
        return "resistente"
    else:
        return "normal"

def get_type_effectiveness(defending_types, attacking_types_filter):
    """
    Calcula las interacciones de un tipo o combinación de tipos contra otros.

    Args:
        defending_types (list): Una lista de los tipos que se defienden.
        attacking_types_filter (list): Una lista de los tipos atacantes a considerar.

    Returns:
        dict: Un diccionario que clasifica a los tipos atacantes en
              'debilidades', 'resistencias', 'inmunidades', sus multiplicadores
              y un desglose para las explicaciones.
    """
    results = {
        'debilidades': [],
        'resistencias': [],
        'inmunidades': [],
        'multiplicadores': {},
        'explanations': {} # Nuevo: para guardar el desglose
    }

    for attacking_type in attacking_types_filter:
        final_multiplier = 1
        explanation_breakdown = []

        for defending_type in defending_types:
            # Obtenemos el multiplicador del atacante contra el defensor.
            # El valor por defecto es 1 (daño normal) si no hay una entrada específica.
            multiplier = TYPE_CHART.get(attacking_type, {}).get(defending_type, 1)
            final_multiplier *= multiplier
            explanation_breakdown.append({'type': defending_type, 'multiplier': multiplier})

        # Guardamos el desglose para la explicación
        results['explanations'][attacking_type] = explanation_breakdown
        
        # Guardamos el multiplicador final para este tipo de ataque
        results['multiplicadores'][attacking_type] = final_multiplier

        # Clasificamos la interacción
        if final_multiplier > 1:
            results['debilidades'].append((attacking_type, final_multiplier))
        elif final_multiplier == 0:
            results['inmunidades'].append((attacking_type, final_multiplier))
        elif final_multiplier < 1:
            results['resistencias'].append((attacking_type, final_multiplier))

    # Ordenamos los resultados para una visualización consistente
    results['debilidades'].sort()
    results['resistencias'].sort()
    results['inmunidades'].sort()

    return results

def get_full_type_chart_data():
    """
    Prepara los datos de la tabla de tipos completa para su visualización.

    Returns:
        dict: Un diccionario que contiene la cabecera y las filas de la tabla,
              listo para ser formateado.
    """
    header = ["Atacante↓/Defensor→"] + ALL_TYPES
    rows = []
    for attacking_type in ALL_TYPES:
        row = [attacking_type]
        for defending_type in ALL_TYPES:
            multiplier = TYPE_CHART.get(attacking_type, {}).get(defending_type, 1)
            row.append(multiplier)
        rows.append(row)
    
    return {"header": header, "rows": rows}

# --- Funciones de Formato de Salida ---

def print_simple_output(data, defending_types, explain=False):
    """Imprime la salida en formato de texto simple y legible."""
    # Caso de la tabla completa
    if not defending_types:
        header = data["header"]
        rows = data["rows"]
        # Imprimir cabecera
        print("\t".join(map(str, header)))
        # Imprimir filas
        for row in rows:
            print("\t".join(map(str, row)))
        return

    print(f"Análisis de tipos: {', '.join(defending_types)}")
    
    # Función auxiliar para generar la explicación
    def generate_explanation_string(attacking_type):
        if not explain or 'explanations' not in data or attacking_type not in data['explanations']:
            return None
        
        breakdown = data['explanations'][attacking_type]
        # Filtrar solo las interacciones que no son neutrales (multiplicador != 1)
        relevant_interactions = [inter for inter in breakdown if inter['multiplier'] != 1]
        
        # Si todo fue neutral, no hay nada que explicar
        if not relevant_interactions:
            return None

        # Priorizar inmunidades en la explicación
        immunities = [inter for inter in relevant_interactions if inter['multiplier'] == 0]
        if immunities:
            cause = immunities[0] # La primera inmunidad es suficiente para el resultado 0x
            return f"  ↳ Inmune a {attacking_type} por la inmunidad de {cause['type']} ({cause['multiplier']}x)."

        # Si no hay inmunidad, detallar las debilidades y resistencias
        parts = []
        for inter in relevant_interactions:
            interaction_word = "debilidad" if inter['multiplier'] > 1 else "resistencia"
            parts.append(f"la {interaction_word} de {inter['type']} ({inter['multiplier']}x)")
        
        if not parts:
            return None
            
        explanation_intro = multiplier_to_text(data['multiplicadores'][attacking_type]).capitalize()
        return f"  ↳ {explanation_intro} a {attacking_type} por " + " y ".join(parts) + "."

    if data['inmunidades']:
        print("\nInmunidades (0x):")
        for type, multiplier in data['inmunidades']:
            print(f"- {type}")
            explanation = generate_explanation_string(type)
            if explanation:
                print(explanation)
    
    if data['resistencias']:
        print("\nResistencias:")
        for type, multiplier in data['resistencias']:
            print(f"- {type} ({multiplier}x)")
            explanation = generate_explanation_string(type)
            if explanation:
                print(explanation)

    if data['debilidades']:
        print("\nDebilidades:")
        for type, multiplier in data['debilidades']:
            print(f"- {type} ({multiplier}x)")
            explanation = generate_explanation_string(type)
            if explanation:
                print(explanation)

def print_csv_output(data, defending_types, format="csv"):
    """Imprime la salida en formato CSV."""
    # Caso de la tabla completa (comando "show" sin tipos)
    if not defending_types:
        header = data['header']
        if format == "csv":
            # La tabla completa en CSV no numérico no es práctica, imprimimos numérico.
            print(",".join(map(str, header)))
            for row in data['rows']:
                print(",".join(map(str, row)))
        else: # csv-numeric
            print(",".join(map(str, header)))
            for row in data['rows']:
                print(",".join(map(str, row)))
        return

    # Caso del comando "generate"
    header = "Combinacion_Defensora,Ataque_Contrario,Multiplicador"
    if format == "csv":
        header += ",Efectividad"
    print(header)
    
    defending_types_str = '+'.join(defending_types)
    # Ordena los multiplicadores por el nombre del tipo atacante para una salida consistente.
    for type, multiplier in sorted(data['multiplicadores'].items()):
        line = f"{defending_types_str},{type},{multiplier}"
        if format == "csv":
            efectividad = multiplier_to_text(multiplier)
            line += f",{efectividad}"
        print(line)

def print_json_output(data, is_numeric):
    """Imprime la salida en formato JSON."""
    if not data.get('multiplicadores'): # Asumimos que es la tabla completa
        print(json.dumps(data, indent=4))
        return

    output = {}
    if is_numeric:
        output = data['multiplicadores']
    else:
        output = {
            "debilidades": [t for t, m in data["debilidades"]],
            "resistencias": [t for t, m in data["resistencias"]],
            "inmunidades": [t for t, m in data["inmunidades"]],
        }
    print(json.dumps(output, indent=4))

# --- Lógica de la CLI ---

def main():
    """
    Función principal que configura y ejecuta la aplicación de línea de comandos.
    """
    parser = argparse.ArgumentParser(
        description="""Herramienta de línea de comandos para calcular la efectividad de los tipos de Pokémon.
        Permite consultar tipos individuales, combinaciones hipotéticas y exportar los resultados en diferentes formatos.""",
        formatter_class=argparse.RawTextHelpFormatter # Mantiene el formato del texto de ayuda
    )

    # Argumento global para el formato de salida
    parser.add_argument(
        "-f", "--format",
        choices=["simple", "csv", "json-text", "json-numeric", "csv-numeric"],
        default="simple",
        help="""Define el formato de la salida.
- simple: Texto plano fácil de leer (por defecto).
- csv: Valores separados por comas con multiplicadores y texto de efectividad.
- csv-numeric: CSV solo con multiplicadores numéricos.
- json-text: Formato JSON con descripciones (ej: 'debil', 'resistente').
- json-numeric: Formato JSON con multiplicadores numéricos (ej: 2, 0.5, 0).
"""
    )

    subparsers = parser.add_subparsers(dest="command", required=True, help="Comandos disponibles")

    # --- Comando "show" ---
    parser_show = subparsers.add_parser(
        "show",
        help="Muestra la efectividad para uno o más tipos existentes. Si no se especifica ningún tipo, muestra la tabla completa.",
        description="Muestra las debilidades, resistencias e inmunidades de los tipos de Pokémon especificados."
    )
    parser_show.add_argument(
        "types",
        nargs="*", # 0 o más argumentos
        metavar="TIPO",
        help=f"Uno o más tipos de Pokémon para analizar. Tipos disponibles: {', '.join(ALL_TYPES)}"
    )
    parser_show.add_argument(
        "--vs",
        nargs="+",
        metavar="TIPO_ATACANTE",
        default=ALL_TYPES,
        help="Opcional. Muestra la efectividad solo contra los tipos atacantes especificados."
    )
    parser_show.add_argument(
        "--all",
        action="store_true",
        help="Selecciona todos los 18 tipos para el análisis."
    )

    # --- Comando "generate" ---
    parser_generate = subparsers.add_parser(
        "generate",
        help="Genera un Pokémon con una combinación de tipos y muestra su tabla de efectividad.",
        description="Analiza una combinación de tipos hipotética (de 2 a más) y muestra sus interacciones defensivas."
    )
    parser_generate.add_argument(
        "types",
        nargs="*", # 0 o más, la validación se hace manualmente
        metavar="TIPO",
        help=f"Dos o más tipos para combinar. Tipos disponibles: {', '.join(ALL_TYPES)}"
    )
    parser_generate.add_argument(
        "--vs",
        nargs="+",
        metavar="TIPO_ATACANTE",
        default=ALL_TYPES,
        help="Opcional. Muestra la efectividad solo contra los tipos atacantes especificados."
    )
    parser_generate.add_argument(
        "--all",
        action="store_true",
        help="Selecciona todos los 18 tipos para generar el Pokémon."
    )
    parser_generate.add_argument(
        "--explain",
        action="store_true",
        help="Muestra una explicación detallada de cada interacción (solo con --format simple)."
    )

    args = parser.parse_args()

    # --- Validación y normalización de argumentos ---
    if args.command == 'generate' and args.explain and args.format != 'simple':
        parser.error("--explain solo se puede usar con --format simple.")

    if args.all:
        normalized_types = ALL_TYPES
    else:
        normalized_types = [t.capitalize() for t in args.types] if hasattr(args, 'types') else []
    
    normalized_vs = [t.capitalize() for t in args.vs] if hasattr(args, 'vs') else ALL_TYPES

    # Usamos un set para validación más eficiente
    valid_types = set(ALL_TYPES)
    # Validamos solo los tipos que no vienen de ALL_TYPES
    types_to_validate = (normalized_types if not args.all else []) + (normalized_vs if args.vs != ALL_TYPES else [])
    for t in types_to_validate:
        if t not in valid_types:
            print(f"Error: Tipo '{t}' no es un tipo de Pokémon válido.")
            parser.exit(1)

    # --- Ejecución de comandos ---
    data = None
    if args.command == "show":
        # Maneja el comando "show".
        # Si no se especifican tipos (y no se usa --all), muestra la tabla completa.
        if not normalized_types:
            data = get_full_type_chart_data()
            # Llama a la función de formato apropiada para la tabla completa.
            if args.format.startswith("csv"):
                print_csv_output(data, [], args.format)
            elif args.format.startswith("json"):
                print_json_output(data, is_numeric=(args.format == 'json-numeric'))
            else:
                print_simple_output(data, [])

        else:
            # Si se especifican tipos, muestra el análisis para cada uno individualmente.
            if args.format == "simple":
                for i, t in enumerate(normalized_types):
                    data = get_type_effectiveness([t], normalized_vs)
                    print_simple_output(data, [t])
                    # Añade un separador entre análisis para mayor claridad.
                    if i < len(normalized_types) - 1:
                        print("\n" + "="*40 + "\n")
            
            elif args.format.startswith("csv"):
                header = "Tipo_Analizado,Ataque_Contrario,Multiplicador"
                if args.format == "csv":
                    header += ",Efectividad"
                print(header)

                for t in normalized_types:
                    data = get_type_effectiveness([t], normalized_vs)
                    for attacking_type, multiplier in sorted(data['multiplicadores'].items()):
                        line = f"{t},{attacking_type},{multiplier}"
                        if args.format == "csv":
                            efectividad = multiplier_to_text(multiplier)
                            line += f",{efectividad}"
                        
                        if t in normalized_vs or not args.vs or len(normalized_vs) == len(ALL_TYPES):
                             print(line)

            elif args.format.startswith("json"):
                # Para JSON, construye un único objeto JSON con una clave para cada tipo.
                full_json_output = {}
                is_numeric = (args.format == "json-numeric")
                for t in normalized_types:
                    data = get_type_effectiveness([t], normalized_vs)
                    if is_numeric:
                        full_json_output[t] = data['multiplicadores']
                    else:
                        full_json_output[t] = {
                            "debilidades": [d for d, m in data["debilidades"]],
                            "resistencias": [r for r, m in data["resistencias"]],
                            "inmunidades": [i for i, m in data["inmunidades"]],
                        }
                print(json.dumps(full_json_output, indent=4))

    elif args.command == "generate":
        # La lógica para "generate" no cambia.
        if not args.all and len(normalized_types) < 2:
            print("Error: El comando 'generate' requiere al menos dos tipos para combinar, o el flag --all.")
            parser.exit(1)
        data = get_type_effectiveness(normalized_types, normalized_vs)
        
        # Llama a las funciones de formato existentes, que funcionan correctamente para "generate".
        if args.format.startswith("csv"):
            print_csv_output(data, normalized_types, args.format)
        elif args.format.startswith("json"):
            print_json_output(data, is_numeric=(args.format == 'json-numeric'))
        else:
            print_simple_output(data, normalized_types, explain=args.explain)


if __name__ == "__main__":
    main()
