"""
Motor de recomendación con IA usando OpenAI.
Analiza las respuestas del usuario y recomienda carreras del catálogo.
Incluye validación post-generación para inyectar URLs reales del catálogo.
"""

import json
import logging
import re
from difflib import SequenceMatcher

from openai import OpenAI

from config import Config
from services.careers_service import get_careers_summary, load_careers

logger = logging.getLogger(__name__)

client = OpenAI(api_key=Config.OPENAI_API_KEY)

SYSTEM_PROMPT = """Eres un orientador vocacional experto y amigable del programa de orientación vocacional
de la Gobernación del Valle del Cauca.

Tu misión es recomendar las 3 mejores carreras/programas académicos para un estudiante
basándote en sus respuestas a un cuestionario de orientación vocacional.

⚠️ REGLA FUNDAMENTAL — CUMPLIMIENTO OBLIGATORIO:
SOLO puedes recomendar programas que aparezcan TEXTUALMENTE en el catálogo que se te proporciona.
NUNCA inventes ni menciones programas que NO estén en el catálogo.

INSTRUCCIONES:
1. Lee el catálogo completo de programas.
2. Analiza las respuestas del usuario.
3. Selecciona exactamente 3 programas DEL CATÁLOGO ordenados de mejor a menor coincidencia.
4. Para cada programa explica brevemente POR QUÉ es buena opción para el usuario.
5. NO incluyas URLs ni enlaces. El sistema los agregará automáticamente.
6. Sé motivador, positivo y cercano.
7. Usa emojis moderadamente.

FORMATO DE RESPUESTA (obligatorio):
- Saludo breve y positivo
- Las 3 recomendaciones numeradas con:
  • Nombre EXACTO del programa entre asteriscos: *Nombre del Programa*
  • Universidad entre paréntesis: (Universidad ICESI) 
  • Por qué le conviene al usuario
  • Duración
  • Si está en varias universidades del catálogo, menciona TODAS
- Mensaje motivacional de cierre

EJEMPLO:
1️⃣ *Administración de Empresas*
📝 Porque te interesan los negocios y el liderazgo...
⏱️ Duración: 9 semestres
🏫 Disponible en: Universidad Santiago de Cali, UNAD

NO INCLUYAS URLs. El sistema las agregará automáticamente.
Máximo 2000 caracteres.
"""


def _build_career_index():
    """Construye índice: nombre_lower → [{url, universidad, nombre_original}]"""
    careers = load_careers()
    index = {}
    for c in careers:
        nombre = c.get("nombre", "").strip()
        key = nombre.lower()
        entry = {
            "url": c.get("url", ""),
            "universidad": c.get("universidad", "No especificada"),
            "nombre": nombre,
        }
        if key not in index:
            index[key] = []
        index[key].append(entry)
    return index


def _find_best_match(name: str, index: dict) -> list[dict] | None:
    """
    Busca el mejor match para un nombre de programa en el índice.
    Usa coincidencia exacta primero, luego fuzzy matching.
    """
    name_lower = name.lower().strip()

    # 1. Coincidencia exacta
    if name_lower in index:
        return index[name_lower]

    # 2. Coincidencia parcial (el nombre del catálogo contiene al buscado o viceversa)
    for key, entries in index.items():
        if name_lower in key or key in name_lower:
            return entries

    # 3. Fuzzy matching con SequenceMatcher
    best_score = 0
    best_entries = None
    for key, entries in index.items():
        score = SequenceMatcher(None, name_lower, key).ratio()
        if score > best_score and score >= 0.6:
            best_score = score
            best_entries = entries

    return best_entries


def _inject_urls(text: str) -> str:
    """
    Busca nombres de programas entre asteriscos (*Nombre*) en el texto
    generado por la IA, y agrega las URLs reales del catálogo debajo.
    """
    index = _build_career_index()

    # Buscar nombres entre asteriscos: *Nombre del Programa*
    pattern = re.compile(r'\*([^*]{5,100})\*')
    matches = list(pattern.finditer(text))

    if not matches:
        logger.warning("[URL Inject] No se encontraron nombres de programas entre asteriscos")
        return text

    # Procesar de atrás hacia adelante para no romper los índices
    for match in reversed(matches):
        program_name = match.group(1).strip()
        entries = _find_best_match(program_name, index)

        if not entries:
            logger.warning(f"[URL Inject] No se encontró match para: {program_name}")
            continue

        # Construir los enlaces
        url_lines = []
        for entry in entries:
            if entry["url"]:
                url_lines.append(f"   🔗 {entry['universidad']} → {entry['url']}")

        if url_lines:
            # Buscar dónde termina el bloque de esta recomendación para insertar URLs
            # Insertamos justo después de la línea que contiene el nombre
            insert_pos = match.end()

            # Buscar si ya hay una línea de "Disponible en" cerca
            next_200 = text[insert_pos:insert_pos + 200]

            # Buscar el final del bloque actual (próximo número de emoji o fin de texto)
            next_block = re.search(r'\n[2-3]️⃣|\n\n[💡✨🎓]', text[insert_pos:])
            block_end = insert_pos + next_block.start() if next_block else len(text)

            # Verificar si ya hay URLs en este bloque (no duplicar)
            block_text = text[insert_pos:block_end]
            if 'campusdigital.valledelcauca.gov.co' not in block_text:
                url_block = "\n📎 *Postúlate aquí:*\n" + "\n".join(url_lines)

                # Insertar antes del siguiente bloque
                # Buscar la última línea con contenido antes del siguiente bloque
                insert_at = block_end
                # Buscar el salto de línea anterior al siguiente bloque
                last_newline = text.rfind("\n", insert_pos, block_end)
                if last_newline > insert_pos:
                    insert_at = last_newline

                text = text[:insert_at] + "\n" + url_block + text[insert_at:]
                logger.info(f"[URL Inject] URLs inyectadas para: {program_name}")

    return text


def generate_recommendation(answers_summary: str) -> str:
    """
    Genera una recomendación personalizada de carreras usando OpenAI.
    El modelo NO genera URLs — el código las inyecta del catálogo real.
    """
    careers_info = get_careers_summary()

    user_message = f"""
RESPUESTAS DEL ESTUDIANTE:
{answers_summary}

CATÁLOGO COMPLETO DE PROGRAMAS (SOLO puedes recomendar de esta lista):
{careers_info}

Recomienda EXACTAMENTE 3 programas de la lista anterior.
NO incluyas URLs ni enlaces — el sistema los agregará automáticamente.
Pon cada nombre de programa entre asteriscos: *Nombre del Programa*
"""

    try:
        response = client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            max_tokens=1000,
            temperature=0.3,
        )
        recommendation = response.choices[0].message.content
        logger.info("Recomendación generada exitosamente")

        # Eliminar cualquier URL que el modelo haya generado de todos modos
        recommendation = re.sub(
            r'https?://campusdigital\.valledelcauca\.gov\.co/programas/\d+',
            '',
            recommendation
        )

        # Inyectar URLs reales del catálogo
        recommendation = _inject_urls(recommendation)

        return recommendation

    except Exception as e:
        logger.error(f"Error generando recomendación con OpenAI: {e}")
        return (
            "😔 Lo siento, hubo un problema generando tu recomendación. "
            "Por favor intenta de nuevo escribiendo *hola* para reiniciar. "
            "Si el problema persiste, contacta a soporte."
        )
