# Helppiu - Chatbot de Orientación Vocacional por WhatsApp

Chatbot inteligente que ayuda a estudiantes a descubrir su carrera ideal mediante un cuestionario de orientación vocacional y recomendaciones personalizadas con IA (OpenAI).

## 📁 Estructura del proyecto

```
Chatbot_Python/
├── app.py                          # Punto de entrada - servidor Flask + webhook
├── config.py                       # Configuración desde variables de entorno
├── chatbot_handler.py              # Lógica central del flujo conversacional
├── requirements.txt                # Dependencias Python
├── .env.example                    # Plantilla de variables de entorno
├── data/
│   └── carreras.json               # Catálogo de carreras (JSON de prueba)
└── services/
    ├── __init__.py
    ├── whatsapp_service.py         # Envío/recepción de mensajes WhatsApp
    ├── conversation_state.py       # Gestión de estado de conversación
    ├── questions.py                # Preguntas de orientación vocacional
    ├── careers_service.py          # Carga de carreras (API o JSON local)
    └── ai_recommendation.py        # Motor de recomendación con OpenAI
```

## 🚀 Instalación

### 1. Clonar e instalar dependencias

```bash
cd Chatbot_Python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
```

Edita `.env` con tus credenciales:

| Variable | Descripción |
|----------|-------------|
| `WHATSAPP_TOKEN` | Token de acceso de la API de WhatsApp Business |
| `WHATSAPP_PHONE_NUMBER_ID` | ID del número de teléfono de WhatsApp Business |
| `WEBHOOK_VERIFY_TOKEN` | Token personalizado para verificar el webhook |
| `OPENAI_API_KEY` | API Key de OpenAI |
| `OPENAI_MODEL` | Modelo de OpenAI (default: `gpt-4o-mini`) |
| `CAREERS_API_URL` | URL del API de carreras (vacío = usar JSON local) |

### 3. Ejecutar el servidor

```bash
# Desarrollo
python app.py

# Producción
gunicorn app:app --bind 0.0.0.0:5000 --workers 4
```

## 🔧 Configurar Webhook en Meta

1. Ve a [Meta for Developers](https://developers.facebook.com/)
2. Crea/selecciona tu app de WhatsApp Business
3. En **Webhooks**, configura:
   - **URL**: `https://tu-dominio.com/webhook`
   - **Token de verificación**: el mismo que pusiste en `WEBHOOK_VERIFY_TOKEN`
4. Suscríbete al campo **messages**

## 💬 Flujo del chatbot

```
Usuario envía "hola"
    ↓
Mensaje de bienvenida + botón "Empezar"
    ↓
Pregunta 1: Intereses generales
    ↓
Pregunta 2: Materias favoritas
    ↓
Pregunta 3: Habilidades personales
    ↓
Pregunta 4: Ambiente de trabajo
    ↓
Pregunta 5: Valores profesionales
    ↓
Pregunta 6: Actividad ideal
    ↓
Resumen de respuestas + confirmación
    ↓
IA analiza respuestas + catálogo de carreras
    ↓
Recomendación personalizada (Top 3 carreras)
    ↓
Opciones: Repetir test | Más información
```

## 🤖 ¿Cómo funciona la IA?

1. Las 6 respuestas del usuario se formatean como un resumen
2. Se carga el catálogo completo de carreras (con descripciones, perfiles y tags)
3. Se envía todo a OpenAI con un prompt de orientador vocacional experto
4. El modelo analiza la compatibilidad y devuelve las 3 mejores carreras con explicaciones

## 🔄 Conectar API de carreras externa

Cuando tengas la URL de tu API, simplemente actualiza en `.env`:

```
CAREERS_API_URL=https://tu-api.com/carreras
```

El API debe retornar JSON con esta estructura:

```json
{
  "carreras": [
    {
      "id": 1,
      "nombre": "Ingeniería de Sistemas",
      "area": "Tecnología",
      "descripcion": "...",
      "perfil": "...",
      "campo_laboral": "...",
      "duracion": "5 años",
      "tags": ["tecnologia", "logica"]
    }
  ]
}
```

## 📝 Comandos del usuario

| Comando | Acción |
|---------|--------|
| `hola` | Inicia la conversación |
| `reiniciar` | Reinicia el test desde cero |
| `reset` | Igual que reiniciar |

## 🛠️ Para producción

- Usa **gunicorn** con workers
- Configura **HTTPS** (requerido por Meta)
- Considera usar **Redis** en vez de memoria para el estado de conversaciones (editar `conversation_state.py`)
- Configura **logs rotativos**
- Añade **rate limiting** para evitar abuso
