"""The Spanish page (es/index.html): Spanish text for everything build.py and shell.html write in English.

build.py imports this only when IBS_LANG=es (it builds es/index.html in a second run). Three sources of text:
  * the catalog (es_catalog.py), swapped into data.py's lists by apply();
  * the strings build.py writes, looked up by t();
  * shell.html's own text, translated by translate_shell() before the page is put together.
Nothing here fails the English build: anything missing falls back to English and is listed by report(), and
check_page() lists any English left in the finished Spanish page.
"""
import re
import sys

import es_catalog as C

WARN = []


def warn(msg):
    WARN.append(msg)


# ---------- The catalog ----------

UNITS = {"per piece": "por pieza", "setup": "configuración", "": ""}


def apply(D, BR):
    """Replace the English catalog in data.py (and the 'you bring' lists) with Spanish, entry by entry."""
    D.AREAS = [(aid, *C.AREAS.get(aid, (name, intro))) for aid, name, intro in D.AREAS]
    D.OWN_PAGES = {aid: (view, C.OWN_PAGE_LEDE.get(aid, lede)) for aid, (view, lede) in D.OWN_PAGES.items()}

    one = []
    for n, area, name, lo, hi, unit, problem, get in D.ONE_TIME:
        es = C.ONE_TIME.get(n)
        if es and es[0] == name and SOURCE_ONE.get(n) in (None, (problem, get)):
            one.append((n, area, es[1], lo, hi, es[2] if unit else "", es[3], es[4]))
        else:
            warn(f"service {n}: English text changed or missing a translation; shown in English")
            one.append((n, area, name, lo, hi, unit, problem, get))
    D.ONE_TIME = one

    mon = []
    for n, area, name, lo, hi, problem, get, builds in D.MONTHLY:
        es = C.MONTHLY.get(n)
        if es and es[0] == name and SOURCE_MON.get(n) in (None, (problem, get)):
            mon.append((n, area, es[1], lo, hi, es[2], es[3], builds))
        else:
            warn(f"monthly service M{n}: English text changed or missing a translation; shown in English")
            mon.append((n, area, name, lo, hi, problem, get, builds))
    D.MONTHLY = mon

    bun = []
    for n, name, lo, hi, slo, shi, monthly, parts, pitch in D.BUNDLES:
        es = C.BUNDLES.get(n)
        if es and es[0] == pitch:
            pitch = es[1]
        else:
            warn(f"bundle B{n}: English text changed or missing a translation; shown in English")
        bun.append((n, C.BUNDLE_NAMES.get(name, name), lo, hi, slo, shi, monthly, parts, pitch))
    D.BUNDLES = bun
    tk = dict(D.TURNKEY)
    es = C.BUNDLES.get(tk["id"])
    if es and es[0] == tk["pitch"]:
        tk["pitch"] = es[1]
    else:
        warn("Turnkey: English text changed or missing a translation; shown in English")
    D.TURNKEY = tk

    D.STARTERS = [C.STARTERS.get(label, (label, q)) for label, q in D.STARTERS]
    D.PLAN_GOALS = [(*C.PLAN_GOALS.get(title, (title, line)), ids) for title, line, ids in D.PLAN_GOALS]

    def bring(phrase):
        if phrase not in C.BRING:
            warn(f"'you bring' line not translated: {phrase!r}")
        return C.BRING.get(phrase, phrase)
    BR.BRING = [(bring(p), keys) for p, keys in BR.BRING]
    if getattr(D, "BRING_BY_KEY", None):
        D.BRING_BY_KEY = {k: [bring(p) for p in ps] for k, ps in D.BRING_BY_KEY.items()}


# The English that each translation was made from (problem and "what you get"), so a later change is noticed.
SOURCE_ONE, SOURCE_MON = C.EN_ONE, C.EN_MONTHLY


# ---------- Strings that build.py writes ----------

T = {
    "and": "y",
    "or": "o",
    " a month": " al mes",
    "a month": "al mes",
    ", with {name} on a page of their own": ", con {name} en una página propia",
    ", {n} monthly": ", {n} mensuales",
    "About": "Aprox.",
    "Add all to cart": "Agregar todo al carrito",
    "Add the set to my month": "Agregar el conjunto a mi mes",
    "Add to cart": "Agregar al carrito",
    "Add to my month": "Agregar a mi mes",
    "As a bundle": "En paquete",
    "Ask about Turnkey": "Preguntar por Turnkey",
    "Ask about this service": "Preguntar por este servicio",
    "Builds on ": "Se apoya en ",
    "Bundle ": "Paquete ",
    "Bundles": "Paquetes",
    "Buying several? Every one-time service, these included, is part of <a href=\"#b1\">B1 Turnkey</a> at 10–20% less than "
    "buying each one.": "¿Vas a comprar varios? Todos los servicios únicos, incluidos estos, forman parte de "
                        "<a href=\"#b1\">B1 Turnkey</a>, un 10–20% más barato que comprarlos por separado.",
    "Costs less in ": "Cuesta menos en ",
    "Details": "Detalles",
    "Each dot is a one-time service, stacked at the price it starts from.":
        "Cada punto es un servicio único, apilado en el precio desde el que empieza.",
    "Every month: ": "Cada mes: ",
    "Every one-time service that fits": "Cada servicio único que te sirva",
    "In development": "En desarrollo",
    "In my month": "En mi mes",
    "Included plans": "Planes incluidos",
    "Included services": "Servicios incluidos",
    "Indicative": "Orientativo",
    "Keep it going with ": "Mantenlo funcionando con ",
    "Monthly": "Mensuales",
    "Monthly service ": "Servicio mensual ",
    "Monthly services": "Servicios mensuales",
    "One-time services by starting price:": "Servicios únicos según su precio inicial:",
    "See {name}": "Ver {name}",
    "Separately": "Por separado",
    "Service ": "Servicio ",
    "Services sold together for less.": "Servicios que se venden juntos por menos.",
    "Services {a} to {b} have a page of their own.": "Los servicios del {a} al {b} tienen su propia página.",
    "Services {a} to {b}, each after the ones it builds on.": "Servicios del {a} al {b}, cada uno después de los que necesita.",
    "Services {a} to {b}.": "Servicios del {a} al {b}.",
    "Step by step": "Paso a paso",
    "This service is in development and can't be ordered yet. The price shown is an indicative range, not an offer or a "
    "quote, and there is no delivery date.":
        "Este servicio está en desarrollo y todavía no se puede pedir. El precio que se muestra es un rango orientativo, no "
        "una oferta ni una cotización, y no hay fecha de entrega.",
    "Turnkey includes the AI systems services, which are in development, so it can't be ordered yet. Its prices are "
    "indicative ranges, not an offer or a quote, and it has no delivery date.":
        "Turnkey incluye los servicios de sistemas de IA, que están en desarrollo, así que todavía no se puede pedir. Sus "
        "precios son rangos orientativos, no una oferta ni una cotización, y no tiene fecha de entrega.",
    "Work done every month to keep something running. Billed on the 1st; cancel with 30 days' notice. Services M1 to M12.":
        "Trabajo que se hace cada mes para que algo siga funcionando. Se factura el día 1; cancela con 30 días de aviso. "
        "Servicios del M1 al M12.",
    "You bring": "Lo que tú aportas",
    "You save": "Ahorras",
    "bundle one-time everything": "paquete servicios únicos todo",
    "if all {n} apply": "si aplican los {n}",
    "monthly service every month": "servicio mensual cada mes",
    "one-time service": "servicio único",
    "services in {n} areas": "servicios en {n} áreas",
    "zero one two three four five six seven eight nine ten eleven twelve":
        "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce",
    "{a} of the {b} one-time services start at $150 or less.": "{a} de los {b} servicios únicos empiezan en $150 o menos.",
    "{c} at {v}": "{c} en {v}",
    "{n} bundles, 10–20% off": "{n} paquetes, 10–20% menos",
    "{n} one-time": "{n} únicos",
    # How it works (build.py STEPS)
    "Talk for 15 to 20 minutes": "Habla con nosotros de 15 a 20 minutos",
    "Tell us what's getting in your way. We match each problem to a listed service.":
        "Cuéntanos qué te está frenando. Relacionamos cada problema con un servicio de la lista.",
    "Get a written quote": "Recibe una cotización por escrito",
    "It lists each service, what you get, the timeline and the price. It's good for 14 days.":
        "Incluye cada servicio, lo que recibes, los plazos y el precio. Es válida por 14 días.",
    "Start with a 50% deposit": "Empieza con un anticipo del 50%",
    "The other 50% is due on delivery. Two rounds of revisions are included.":
        "El otro 50% se paga a la entrega. Incluye dos rondas de cambios.",
    "Add monthly help if you want it": "Agrega ayuda mensual si la quieres",
    "Monthly services bill on the 1st. Cancel with 30 days' notice.":
        "Los servicios mensuales se facturan el día 1. Cancela con 30 días de aviso.",
}
MISSED = set()


def t(text):
    if text not in T:
        MISSED.add(text)
        return text
    return T[text]


# ---------- shell.html ----------

# The text of a tag (whole, spaces evened out) or of an attribute value -> Spanish.
TEXT = {
    "Business Solutions": "Business Solutions",
    "Services": "Servicios",
    "Bundles": "Paquetes",
    "Monthly plans": "Planes mensuales",
    "How it works": "Cómo funciona",
    "Sign in": "Iniciar sesión",
    "Contact us": "Contacto",
    "Menu": "Menú",
    "Home": "Inicio",
    "Cart": "Carrito",
    "Request a call": "Pedir una llamada",
    "Name the problem.": "Nombra el problema.",
    "See the price.": "Mira el precio.",
    "Impact Business Solutions fixes what slows a small business down. All {{N_SERVICES}} services and {{N_BUNDLES}} "
    "bundles are listed with what you get and a starter price.":
        "Impact Business Solutions resuelve lo que frena a un negocio pequeño. Los {{N_SERVICES}} servicios y "
        "{{N_BUNDLES}} paquetes aparecen con lo que recibes y un precio inicial.",
    "Browse services": "Ver servicios",
    "What’s getting in your way?": "¿Qué te está frenando?",
    "Search": "Buscar",
    "See all in Services": "Ver todos en Servicios",
    "Clear": "Borrar",
    "Or start with a common one": "O empieza con uno común",
    "Tap or click the dots": "Toca o haz clic en los puntos",
    "Browse by area": "Explora por área",
    "{{N_SERVICES}} services in {{N_AREAS}} areas. Each dot is a one-time service, and each blue pill is a monthly one.":
        "{{N_SERVICES}} servicios en {{N_AREAS}} áreas. Cada punto es un servicio único y cada píldora azul, uno mensual.",
    "What it costs to start": "Lo que cuesta empezar",
    "See every price": "Ver todos los precios",
    "Start with a bundle": "Empieza con un paquete",
    "Listed services sold together for 10–20% less than buying each one.":
        "Servicios de la lista que se venden juntos por un 10–20% menos que comprar cada uno.",
    "See all {{N_BUNDLES}} bundles": "Ver los {{N_BUNDLES}} paquetes",
    "From the first call to the finished work.": "De la primera llamada al trabajo terminado.",
    "More on how it works": "Más sobre cómo funciona",
    "Start with a 15 to 20 minute call": "Empieza con una llamada de 15 a 20 minutos",
    "Tell us what’s getting in your way. We follow up with a written quote.":
        "Cuéntanos qué te está frenando. Después te enviamos una cotización por escrito.",
    "All {{N_SERVICES}}, grouped by area{{OWN_NOTE}}. Search by the problem you have, or jump to an area.":
        "Los {{N_SERVICES}}, agrupados por área{{OWN_NOTE}}. Busca por el problema que tienes o salta a un área.",
    "Search services": "Buscar servicios",
    "A number is a one-time service, paid once.": "Un número es un servicio único, que se paga una vez.",
    "M is a monthly service, billed monthly.": "M es un servicio mensual, que se factura cada mes.",
    "The bar under a price shows how it compares with the rest.": "La barra bajo un precio muestra cómo se compara con los demás.",
    "Nothing matches “": "Nada coincide con “",
    "Try one plain word, such as invoices, reviews or website.": "Prueba con una sola palabra, como facturas, reseñas o sitio.",
    "Clear the search": "Borrar la búsqueda",
    "Want something looked after every month? See": "¿Quieres que algo se atienda cada mes? Mira",
    ". Buying several?": ". ¿Vas a comprar varios? Los",
    "take 10–20% off.": "cuestan un 10–20% menos.",
    "Listed services sold together for 10–20% less than buying each one. Every part is also listed on its own.":
        "Servicios de la lista que se venden juntos por un 10–20% menos que comprar cada uno. Cada parte también aparece por separado.",
    "We keep it running so you don’t have to. {{N_PLANS}} plans, each a set amount of work done for you every month. Add "
    "the ones you want and watch your month add up.":
        "Lo mantenemos funcionando para que tú no tengas que hacerlo. {{N_PLANS}} planes, cada uno con una cantidad fija de "
        "trabajo hecha para ti cada mes. Agrega los que quieras y mira cómo se suma tu mes.",
    "Every month": "Cada mes",
    "Bill day": "Día de cobro",
    "Billed on the 1st": "Se factura el día 1",
    "Prices here are starter ranges. Your written quote gives the exact price.":
        "Estos precios son rangos iniciales. Tu cotización por escrito da el precio exacto.",
    "30 days’ notice to stop": "30 días de aviso para terminar",
    "Cancel any plan with 30 days’ notice.": "Cancela cualquier plan con 30 días de aviso.",
    "Set hours every month": "Horas fijas cada mes",
    "Work beyond a plan’s hours is quoted as a one-time service.": "El trabajo que pase de las horas del plan se cotiza como servicio único.",
    "Your month": "Tu mes",
    "What we’d look after for you": "Lo que atenderíamos por ti",
    "Nothing handed off yet. Add a plan and it lands here.": "Todavía no has delegado nada. Agrega un plan y aparecerá aquí.",
    "Request a call about my month": "Pedir una llamada sobre mi mes",
    "See my cart": "Ver mi carrito",
    "Starter ranges in US dollars, billed on the 1st.": "Rangos iniciales en dólares estadounidenses, facturados el día 1.",
    "Save with a set": "Ahorra con un conjunto",
    "Plans that work best together, for 10–20% less each month.": "Planes que funcionan mejor juntos, por un 10–20% menos cada mes.",
    "From the first call to the finished work, in four steps.": "De la primera llamada al trabajo terminado, en cuatro pasos.",
    "What stays yours": "Lo que sigue siendo tuyo",
    "Your accounts": "Tus cuentas",
    "Forms, booking, payments, email lists, analytics and ad accounts are set up in your name and belong to you.":
        "Los formularios, las reservas, los pagos, las listas de correo, la analítica y las cuentas de anuncios se crean a tu "
        "nombre y son tuyos.",
    "Your approval": "Tu aprobación",
    "Nothing is published, printed or sent until you approve the final wording.":
        "No se publica, imprime ni envía nada hasta que apruebes el texto final.",
    "Your customers’ words": "Las palabras de tus clientes",
    "Reviews and testimonials come from your real customers. We never write them for you.":
        "Las reseñas y los testimonios vienen de tus clientes reales. Nunca los escribimos por ti.",
    "Good to know": "Bueno saber",
    "Prices are starter ranges in US dollars. Your written quote gives the exact price.":
        "Los precios son rangos iniciales en dólares estadounidenses. Tu cotización por escrito da el precio exacto.",
    "Monthly services include a set number of hours. Work beyond that is quoted as a one-time service.":
        "Los servicios mensuales incluyen un número fijo de horas. El trabajo adicional se cotiza como servicio único.",
    "Domain, hosting, software, printing and ad spend are billed separately, at cost or with a 10–20% markup shown on your quote.":
        "El dominio, el alojamiento, el software, la impresión y la inversión en anuncios se cobran aparte, al costo o con un "
        "recargo del 10–20% que aparece en tu cotización.",
    "Tax filing and legal review stay with your CPA or attorney.":
        "Las declaraciones de impuestos y la revisión legal siguen a cargo de tu contador (CPA) o abogado.",
    "Ready to talk it through?": "¿Listo para hablarlo?",
    "Pick a time for a 15 to 20 minute call.": "Elige un horario para una llamada de 15 a 20 minutos.",
    "Your cart": "Tu carrito",
    "What you’re about to order, with a starter price for the lot and bundles applied for you. Your placed orders are further down.":
        "Lo que estás por pedir, con un precio inicial del total y los paquetes ya aplicados. Tus pedidos hechos están más abajo.",
    "Your cart is empty.": "Tu carrito está vacío.",
    "Add services from the Services page, or start from a bundle.": "Agrega servicios desde la página Servicios o empieza con un paquete.",
    "See bundles": "Ver paquetes",
    "Starter price": "Precio inicial",
    "Starter ranges in US dollars. Your written quote gives the exact price.":
        "Rangos iniciales en dólares estadounidenses. Tu cotización por escrito da el precio exacto.",
    "Request a call about this cart": "Pedir una llamada sobre este carrito",
    "Copy the cart": "Copiar el carrito",
    "Empty the cart": "Vaciar el carrito",
    "Copying is blocked here. Select the text below instead.": "Aquí no se puede copiar. Selecciona el texto de abajo.",
    "Place this order": "Hacer este pedido",
    "No payment now. We confirm the details with you, send a written quote, and start after a 50% deposit. You get a "
    "tracker link to follow every step, like a delivery tracker.":
        "No pagas nada ahora. Confirmamos los detalles contigo, te enviamos una cotización por escrito y empezamos después de "
        "un anticipo del 50%. Recibes un enlace de seguimiento para ver cada paso, como el rastreo de un envío.",
    "Services in development are sent as interest only. They are not part of the order, and they have no agreed price or "
    "delivery date yet.":
        "Los servicios en desarrollo se envían solo como interés. No forman parte del pedido y todavía no tienen precio ni "
        "fecha de entrega acordados.",
    "Your name": "Tu nombre",
    "Enter your name.": "Escribe tu nombre.",
    "Business name": "Nombre del negocio",
    "(optional)": "(opcional)",
    "Email": "Correo electrónico",
    "Enter an email address, such as name@example.com.": "Escribe un correo electrónico, como nombre@ejemplo.com.",
    "Phone": "Teléfono",
    "Anything we should know?": "¿Algo que debamos saber?",
    "Leave this empty": "Deja esto vacío",
    "Place the order": "Hacer el pedido",
    "Order placed": "Pedido hecho",
    "Order": "Pedido",
    "is in": "recibido",
    "We’ve noted your interest": "Anotamos tu interés",
    "No order was placed and nothing is due. We’ll write to": "No se hizo ningún pedido y no debes nada. Escribiremos a",
    "when a pilot opens. There is no agreed price or delivery date yet.":
        "cuando se abra un piloto. Todavía no hay precio ni fecha de entrega acordados.",
    "We’ll be in touch at": "Te escribiremos a",
    "to set up a quick call, then send a written quote.": "para acordar una llamada breve y luego enviarte una cotización por escrito.",
    "Follow every step on your tracker: when the quote goes out, when work starts, versions to approve, and your finished "
    "files to download.":
        "Sigue cada paso en tu página de seguimiento: cuándo sale la cotización, cuándo empieza el trabajo, las versiones por "
        "aprobar y tus archivos terminados para descargar.",
    "Open my order tracker": "Abrir el seguimiento de mi pedido",
    "Copy the tracker link": "Copiar el enlace de seguimiento",
    "Bookmark the tracker. Anyone with the link can see this order’s progress, so share it only with people you trust.":
        "Guarda el enlace de seguimiento. Cualquiera que lo tenga puede ver el avance de este pedido, así que compártelo solo "
        "con personas de confianza.",
    "Your orders": "Tus pedidos",
    "Sign in to see every order you’ve placed and follow each one, step by step.":
        "Inicia sesión para ver todos tus pedidos y seguir cada uno, paso a paso.",
    "Use the email you ordered with. Signing in also fills in the order form for you.":
        "Usa el correo con el que hiciste el pedido. Al iniciar sesión también se llena el formulario de pedido por ti.",
    "or": "o",
    "Email me a sign-in code": "Envíame un código de acceso por correo",
    "Send code": "Enviar código",
    "Enter the 6-digit code we sent to": "Escribe el código de 6 dígitos que enviamos a",
    "It can take a minute. Check your spam folder too.": "Puede tardar un minuto. Revisa también tu carpeta de spam.",
    "Use a different email": "Usar otro correo",
    "Signed in as": "Sesión iniciada como",
    "Sign out": "Cerrar sesión",
    "No orders yet.": "Todavía no hay pedidos.",
    "Place the order in your cart, and you can follow it here.": "Haz el pedido de tu carrito y podrás seguirlo aquí.",
    "Paid so far": "Pagado hasta ahora",
    "Due now": "Por pagar ahora",
    "Request a call or ask a question": "Pide una llamada o haz una pregunta",
    "Suggest a time for a 15 to 20 minute call, or just ask. This isn’t an order or an appointment, and nothing is due. We reply to confirm.":
        "Propón un horario para una llamada de 15 a 20 minutos, o solo pregunta. Esto no es un pedido ni una cita, y no debes "
        "nada. Te respondemos para confirmar.",
    "Preview only.": "Solo vista previa.",
    "Nothing is sent from this copy of the page.": "Desde esta copia de la página no se envía nada.",
    "Suggest a day": "Propón un día",
    "Sun": "Dom", "Mon": "Lun", "Tue": "Mar", "Wed": "Mié", "Thu": "Jue", "Fri": "Vie", "Sat": "Sáb",
    "Suggest a time": "Propón una hora",
    "Your details": "Tus datos",
    "What would you like?": "¿Qué te gustaría?",
    "A call": "Una llamada",
    "To ask a question": "Hacer una pregunta",
    "To hear when a service opens": "Saber cuándo se abre un servicio",
    "(optional if you gave an email)": "(opcional si diste un correo)",
    "What’s getting in your way, or your question": "Qué te está frenando, o tu pregunta",
    "Pick a time first.": "Primero elige una hora.",
    "Send the request": "Enviar la solicitud",
    "We use these details only to reply, and delete them 90 days after we’re done.":
        "Usamos estos datos solo para responderte y los borramos 90 días después de terminar.",
    "Request sent": "Solicitud enviada",
    "We’ve got your request": "Recibimos tu solicitud",
    "This isn’t an order or a confirmed appointment, and nothing is due. We’ll reply to confirm a time or answer your "
    "question. Reference:":
        "Esto no es un pedido ni una cita confirmada, y no debes nada. Te responderemos para confirmar un horario o contestar "
        "tu pregunta. Referencia:",
    "Copy the details": "Copiar los datos",
    "Send another request": "Enviar otra solicitud",
    "{{N_SERVICES}} services and {{N_BUNDLES}} bundles for small businesses, each with a starter price.":
        "{{N_SERVICES}} servicios y {{N_BUNDLES}} paquetes para negocios pequeños, cada uno con un precio inicial.",
    "Pages": "Páginas",
    "Contact": "Contacto",
    "[Phone number: to be added]": "[Teléfono: por agregar]",
    "[Email address: to be added]": "[Correo electrónico: por agregar]",
    "Starter prices in US dollars as of {{AS_OF}}.": "Precios iniciales en dólares estadounidenses al {{AS_OF}}.",
    "View my cart": "Ver mi carrito",
    # attribute values
    "Impact Business Solutions, home": "Impact Business Solutions, inicio",
    "Main": "Principal",
    "Such as missed calls": "Por ejemplo, llamadas perdidas",
    "Type a problem or a service": "Escribe un problema o un servicio",
    "How to read the list": "Cómo leer la lista",
    "Areas": "Áreas",
    "Tracker link": "Enlace de seguimiento",
    "name@example.com": "nombre@ejemplo.com",
    "Previous month": "Mes anterior",
    "Next month": "Mes siguiente",
    "Booking details": "Datos de la solicitud",
    "{{N_SERVICES}} small-business services and {{N_BUNDLES}} bundles from Impact Business Solutions, each listed with "
    "what you get and a starter price.":
        "{{N_SERVICES}} servicios y {{N_BUNDLES}} paquetes de Impact Business Solutions para negocios pequeños, cada uno con "
        "lo que recibes y un precio inicial.",
}
KEEP = {"Impact", "Impact Business Solutions", "Business Solutions", "English", "EN", ": see this page in English"}   # names, the same in both languages

# Exact pieces of the page's script -> Spanish. Text the team reads (sent with an order or a request) stays English,
# with a note that it came from the Spanish page, so a partner knows to reply in Spanish.
SCRIPT = [
    ("' of '+items.length+'<span class=\"vh\"> services shown</span>'", "' de '+items.length+'<span class=\"vh\"> servicios mostrados</span>'"),
    ("lines.push('On the '+esc(pages[id].name)+' page: '+pages[id].links.join(', '));",
     "lines.push('En la página '+esc(pages[id].name)+': '+pages[id].links.join(', '));"),
    ("lines.push('Bundles that match: '+links.join(', '));", "lines.push('Paquetes que coinciden: '+links.join(', '));"),
    ("(n+(n===1?' service matches.':' services match.')+(n>3?' The first three:':''))",
     "(n+(n===1?' servicio coincide.':' servicios coinciden.')+(n>3?' Los tres primeros:':''))"),
    ("('Nothing matches \\u201c'+findQ.value.trim()+'\\u201d. Try one plain word, such as invoices.')",
     "('Nada coincide con \\u201c'+findQ.value.trim()+'\\u201d. Prueba con una sola palabra, como facturas.')"),
    ("'<small>Indicative </small>'", "'<small>Orientativo </small>'"),
    ("'<small> · in development</small>'", "'<small> · en desarrollo</small>'"),
    ("ansAll.textContent='See all '+n+' in Services';", "ansAll.textContent='Ver los '+n+' en Servicios';"),
    ("function per(s){return s.monthly?'<small> a month</small>':'';}", "function per(s){return s.monthly?'<small> al mes</small>':'';}"),
    ("parts.push(range(t.mon[0],t.mon[1])+' a month');}\n    return parts.join(' and ');",
     "parts.push(range(t.mon[0],t.mon[1])+' al mes');}\n    return parts.join(' y ');"),
    ("'<span class=\"pr dev\">In development: interest only</span>'", "'<span class=\"pr dev\">En desarrollo: solo interés</span>'"),
    ("aria-label=\"Remove '+esc(s.name)+'\"", "aria-label=\"Quitar '+esc(s.name)+'\""),
    ("el.innerHTML='Your cart comes with this booking: '+n+(n===1?' service':' services')+', '+priceLine(p.t)+'. <a href=\"#my-list\">Edit the cart</a>';",
     "el.innerHTML='Tu carrito va con esta solicitud: '+n+(n===1?' servicio':' servicios')+', '+priceLine(p.t)+'. <a href=\"#my-list\">Editar el carrito</a>';"),
    ("count=n+(n===1?' service':' services'),t=p.t;", "count=n+(n===1?' servicio':' servicios'),t=p.t;"),
    ("(b.getAttribute('data-on')||'In your cart'):(b.getAttribute('data-off')||'Add to cart');",
     "(b.getAttribute('data-on')||'En tu carrito'):(b.getAttribute('data-off')||'Agregar al carrito');"),
    ("(b.getAttribute('data-on')||'In your cart'):(b.getAttribute('data-off')||'Add all to cart');",
     "(b.getAttribute('data-on')||'En tu carrito'):(b.getAttribute('data-off')||'Agregar todo al carrito');"),
    ("count+(n&&nDev===n?' on your interest list':' in your cart');", "count+(n&&nDev===n?' en tu lista de interés':' en tu carrito');"),
    ("esc(b.name)+' bundle</a><span class=\"pr\">'", "'Paquete '+esc(b.name)+'</a><span class=\"pr\">'"),
    ("'<small>'+(b.monthly?'a month, ':'')+'instead of '+range(b.slo,b.shi)+'</small>",
     "'<small>'+(b.monthly?'al mes, ':'')+'en lugar de '+range(b.slo,b.shi)+'</small>"),
    ("'<div><dt>One-time</dt><dd>'", "'<div><dt>Únicos</dt><dd>'"),
    ("'<div><dt>Monthly</dt><dd>'+range(t.mon[0],t.mon[1])+'<small> a month</small></dd></div>'",
     "'<div><dt>Mensuales</dt><dd>'+range(t.mon[0],t.mon[1])+'<small> al mes</small></dd></div>'"),
    ("cut.push(range(t.cutMon[0],t.cutMon[1])+' a month');}", "cut.push(range(t.cutMon[0],t.cutMon[1])+' al mes');}"),
    ("'<div class=\"cut\"><dt>Bundle savings, already taken off</dt><dd>'+cut.join(' and ')",
     "'<div class=\"cut\"><dt>Ahorro por paquetes, ya descontado</dt><dd>'+cut.join(' y ')"),
    ("return '<li class=\"tip\"><span>Add <b>'+tip.add+' '+esc(s.name)+'</b> ('+range(s.lo,s.hi)+(s.monthly?' a month':'')+') to complete the <b>'+esc(b.name)+\n"
     "        '</b> bundle. Together they cost '+range(b.lo,b.hi)+' instead of '+range(b.slo,b.shi)+(b.monthly?' a month':'')+'.</span>'+",
     "return '<li class=\"tip\"><span>Agrega <b>'+tip.add+' '+esc(s.name)+'</b> ('+range(s.lo,s.hi)+(s.monthly?' al mes':'')+') para completar el paquete <b>'+esc(b.name)+\n"
     "        '</b>. Juntos cuestan '+range(b.lo,b.hi)+' en lugar de '+range(b.slo,b.shi)+(b.monthly?' al mes':'')+'.</span>'+"),
    ("aria-pressed=\"false\"><span>Add to cart</span><span class=\"vh\">: '+esc(s.name)", "aria-pressed=\"false\"><span>Agregar al carrito</span><span class=\"vh\">: '+esc(s.name)"),
    ("$('ml-copy').textContent='Copy the cart';", "$('ml-copy').textContent='Copiar el carrito';"),
    ("$('slip-sub').textContent='What we’d look after, starting '+monthName+' 1';",
     "$('slip-sub').textContent='Lo que atenderíamos por ti, a partir del 1 de '+monthName;"),
    ("esc(b.name)+' set<small>'", "'Conjunto '+esc(b.name)+'<small>'"),
    ("'. <b>Instead of '+range(b.slo,b.shi)+'</b></small></span>'", "'. <b>En lugar de '+range(b.slo,b.shi)+'</b></small></span>'"),
    ("var tot='<div><dt>Each month</dt><dd>'", "var tot='<div><dt>Cada mes</dt><dd>'"),
    ("'<div class=\"cut\"><dt>Set savings, taken off</dt><dd>'", "'<div class=\"cut\"><dt>Ahorro por conjuntos, ya descontado</dt><dd>'"),
    ("'<div class=\"yr\"><dt>Over a year</dt><dd>'", "'<div class=\"yr\"><dt>En un año</dt><dd>'"),
    ("$('slip-one').innerHTML='Your cart also has '+ones+(ones===1?' one-time service':' one-time services')+'. <a href=\"#my-list\">See it all</a>';",
     "$('slip-one').innerHTML='Tu carrito también tiene '+ones+(ones===1?' servicio único':' servicios únicos')+'. <a href=\"#my-list\">Ver todo</a>';"),
    ("$('slip-say').textContent='Added to your month. Each month: '+range(t.mon[0],t.mon[1])+'.';",
     "$('slip-say').textContent='Agregado a tu mes. Cada mes: '+range(t.mon[0],t.mon[1])+'.';"),
    ("STAGE_NAMES=['Order received','Quote sent','Deposit in','In the works','Your review','Delivered'];",
     "STAGE_NAMES=['Pedido recibido','Cotización enviada','Anticipo recibido','En proceso','Tu revisión','Entregado'];"),
    ("cart.setAttribute('aria-label','Cart'+(n?', '+n+(n===1?' service':' services'):'')+(state==='review'?'. An order is ready for your review':state==='active'?'. '+lead.id+' is at '+STAGE_NAMES[lead.stage]:state==='done'?'. All orders delivered':''));",
     "cart.setAttribute('aria-label','Carrito'+(n?', '+n+(n===1?' servicio':' servicios'):'')+(state==='review'?'. Hay un pedido listo para tu revisión':state==='active'?'. '+lead.id+': '+STAGE_NAMES[lead.stage]:state==='done'?'. Todos los pedidos entregados':''));"),
    ("a.textContent=s?'My orders':'Sign in';", "a.textContent=s?'Mis pedidos':'Iniciar sesión';"),
    ("$('mo-lede').textContent=s?'Every order you’ve placed: where it stands, when to expect it, what’s paid and your files.':'Sign in to see every order you’ve placed and follow each one, step by step.';",
     "$('mo-lede').textContent=s?'Todos tus pedidos: en qué etapa van, cuándo esperarlos, lo pagado y tus archivos.':'Inicia sesión para ver todos tus pedidos y seguir cada uno, paso a paso.';"),
    ("return '<li class=\"mo-offer\"><b>One more service completes your '+esc(f.name)+' bundle</b>'+\n"
     "        '<p>Add '+esc(f.missing+' '+svc[f.missing].name)+' and the bundle price applies: you save '+money(f.save_lo)+'–'+money(f.save_hi)+' against buying the parts one by one.</p>'+",
     "return '<li class=\"mo-offer\"><b>Un servicio más completa tu paquete '+esc(f.name)+'</b>'+\n"
     "        '<p>Agrega '+esc(f.missing+' '+svc[f.missing].name)+' y se aplica el precio del paquete: ahorras '+money(f.save_lo)+'–'+money(f.save_hi)+' frente a comprar las partes por separado.</p>'+"),
    ("(inCart?'In your cart':'Add it to my cart')", "(inCart?'En tu carrito':'Agregarlo a mi carrito')"),
    ("return k+' '+bundles[i].name+' bundle';", "return k+' Paquete '+bundles[i].name;"),
    ("'<p class=\"mo-eta late\">Taking longer than planned. The new date will show here.</p>'",
     "'<p class=\"mo-eta late\">Está tardando más de lo previsto. La nueva fecha aparecerá aquí.</p>'"),
    ("'<p class=\"mo-eta\">Expected by '", "'<p class=\"mo-eta\">Fecha prevista: '"),
    ("(m.price?'Price '+usd(m.price)+' · ':'')+'paid '+usd(m.paid)+' · '+(m.due>0?'<b>'+usd(m.due)+' due now</b>':'nothing due now')",
     "(m.price?'Precio '+usd(m.price)+' · ':'')+'pagado '+usd(m.paid)+' · '+(m.due>0?'<b>'+usd(m.due)+' por pagar ahora</b>':'nada por pagar ahora')"),
    ("'<p class=\"mo-rate\">You rated this '+'★★★★★'.slice(0,rate.stars)+'. Thank you!</p>'",
     "'<p class=\"mo-rate\">Lo calificaste con '+'★★★★★'.slice(0,rate.stars)+'. ¡Gracias!</p>'"),
    ("'#rate\">How did we do? Leave a quick review</a></p>'", "'#rate\">¿Cómo lo hicimos? Deja una reseña breve</a></p>'"),
    ("'</b><span>Placed '+esc(when(o.created))", "'</b><span>Hecho el '+esc(when(o.created))"),
    ("'<span class=\"mo-flag\">Ready for your review</span>'", "'<span class=\"mo-flag\">Listo para tu revisión</span>'"),
    ("(o.review?'Review it now':files.length?'Open the tracker':'Open the tracker')",
     "(o.review?'Revisarlo ahora':'Abrir el seguimiento')"),
    ("moErr('Enter an email address, such as name@example.com.');", "moErr('Escribe un correo electrónico, como nombre@ejemplo.com.');"),
    ("btn.disabled=true;btn.textContent='Sending…';moErr('');", "btn.disabled=true;btn.textContent='Enviando…';moErr('');"),
    ("moErr(r.b.error||'We couldn’t send the code. Try again.');", "moErr('No pudimos enviar el código. Inténtalo de nuevo.');"),
    ("moErr('We couldn’t reach the sign-in service. Check your connection.');", "moErr('No pudimos conectar con el servicio de acceso. Revisa tu conexión.');"),
    ("btn.textContent='Send code';", "btn.textContent='Enviar código';"),
    ("moErr('The code has 6 digits.');", "moErr('El código tiene 6 dígitos.');"),
    ("moErr(r.b.error||'That code didn’t work.');", "moErr('Ese código no funcionó.');"),
    ("moErr(r.b.error||'Google sign-in didn’t go through.');", "moErr('No se pudo iniciar sesión con Google.');"),
    ("$('od-h').textContent=only?'Tell us you\\u2019re interested':'Place this order';",
     "$('od-h').textContent=only?'Dinos que te interesa':'Hacer este pedido';"),
    ("$('od-dev').textContent=only?'These services are in development. No order is placed and nothing is due. There is no agreed price or delivery date yet; we\\u2019ll contact you when a pilot opens.'\n"
     "      :'Services in development are sent as interest only. They are not part of the order, and they have no agreed price or delivery date yet.';",
     "$('od-dev').textContent=only?'Estos servicios están en desarrollo. No se hace ningún pedido y no debes nada. Todavía no hay precio ni fecha de entrega acordados; te contactaremos cuando se abra un piloto.'\n"
     "      :'Los servicios en desarrollo se envían solo como interés. No forman parte del pedido y todavía no tienen precio ni fecha de entrega acordados.';"),
    ("$('od-go').textContent=only?'Send my interest':'Place the order';", "$('od-go').textContent=only?'Enviar mi interés':'Hacer el pedido';"),
    ("el.innerHTML='Your last order, '+esc(last.id)+': <a href=\"'+esc(trackLink(last))+'\">open its tracker</a>';",
     "el.innerHTML='Tu último pedido, '+esc(last.id)+': <a href=\"'+esc(trackLink(last))+'\">abrir su seguimiento</a>';"),
    ("go.disabled=true;go.textContent='Sending…';err.hidden=true;", "go.disabled=true;go.textContent='Enviando…';err.hidden=true;"),
    ("var note=((dv.length?'[Interest only, in development, not an order: '+dv.join(', ')+'] ':'')+$('od-note').value.trim()).slice(0,1500);",
     "var note=('[Spanish page] '+(dv.length?'[Interest only, in development, not an order: '+dv.join(', ')+'] ':'')+$('od-note').value.trim()).slice(0,1500);"),
    ("$('od-tag').textContent=only?'Interest noted':'Order placed';", "$('od-tag').textContent=only?'Interés anotado':'Pedido hecho';"),
    ("err.textContent=(x&&x.message)||'We couldn’t send the order. Check your connection and try again, or book a call.';",
     "err.textContent='No pudimos enviar el pedido. Revisa tu conexión e inténtalo de nuevo, o pide una llamada.';"),
    ("go.disabled=false;go.textContent='Place the order';", "go.disabled=false;go.textContent='Hacer el pedido';"),
    ("btn.textContent='Copied';", "btn.textContent='Copiado';"),
    ("copyOut(['My cart from Impact Business Solutions (starter prices)'].concat(listLines(p),['Total: '+priceLine(p.t)]).join('\\n')",
     "copyOut(['Mi carrito de Impact Business Solutions (precios iniciales)'].concat(listLines(p),['Total: '+priceLine(p.t)]).join('\\n')"),
    ("lines.push(b.tag+' '+b.name+' bundle ('+b.parts.join(', ')+'): '+range(b.lo,b.hi)+(b.monthly?' a month':''));",
     "lines.push(b.tag+' Paquete '+b.name+' ('+b.parts.join(', ')+'): '+range(b.lo,b.hi)+(b.monthly?' al mes':''));"),
    ("lines.push(k+' '+s.name+': '+(s.dev?'interested (in development, not an order)':range(s.lo,s.hi)+(s.monthly?' a month':'')));",
     "lines.push(k+' '+s.name+': '+(s.dev?'interés (en desarrollo, no es un pedido)':range(s.lo,s.hi)+(s.monthly?' al mes':'')));"),
    ("about.textContent=askFor.length?'About: '", "about.textContent=askFor.length?'Sobre: '"),
    ("'<button type=\"button\" class=\"slot\" disabled aria-label=\"'+t+', taken\">'", "'<button type=\"button\" class=\"slot\" disabled aria-label=\"'+t+', ocupado\">'"),
    ("picked.textContent=bk.min==null?('Pick a time on '+day+'.'):(day+' at '+sayTime(bk.min));",
     "picked.textContent=bk.min==null?('Elige una hora el '+day+'.'):(day+' a las '+sayTime(bk.min));"),
    ("booking.ref='preview, not sent';", "booking.ref='vista previa, no enviada';"),
    ("message:(booking.biz?'Business: '+booking.biz+'\\n':'')+booking.note,",
     "message:'[Spanish page] '+(booking.biz?'Business: '+booking.biz+'\\n':'')+booking.note,"),
    ("err.textContent=(x.b&&x.b.error)||'That didn’t send. Try again in a moment.';", "err.textContent='No se envió. Inténtalo de nuevo en un momento.';"),
    ("err.textContent='That didn’t send. Check your connection and try again.';", "err.textContent='No se envió. Revisa tu conexión e inténtalo de nuevo.';"),
    ("var lines=['Request to Impact Business Solutions, reference '+booking.ref+' (not an order or an appointment)'];",
     "var lines=['Solicitud a Impact Business Solutions, referencia '+booking.ref+' (no es un pedido ni una cita)'];"),
    ("lines.push('Suggested time: '+sayDate(fromKey(booking.date))+' at '+sayTime(booking.min));",
     "lines.push('Horario propuesto: '+sayDate(fromKey(booking.date))+' a las '+sayTime(booking.min));"),
    ("lines.push('Name: '+booking.name);", "lines.push('Nombre: '+booking.name);"),
    ("if(booking.biz){lines.push('Business: '+booking.biz);}", "if(booking.biz){lines.push('Negocio: '+booking.biz);}"),
    ("if(booking.email){lines.push('Email: '+booking.email);}", "if(booking.email){lines.push('Correo: '+booking.email);}"),
    ("if(booking.phone){lines.push('Phone: '+booking.phone);}", "if(booking.phone){lines.push('Teléfono: '+booking.phone);}"),
    ("if(booking.note){lines.push('Notes: '+booking.note);}", "if(booking.note){lines.push('Notas: '+booking.note);}"),
    ("lines.push('List: '+booking.list.join('; '));", "lines.push('Lista: '+booking.list.join('; '));"),
    ("$('bk-when').textContent=booking.date?'Suggested: '+sayDate(fromKey(booking.date))+' at '+sayTime(booking.min):'';",
     "$('bk-when').textContent=booking.date?'Propuesto: '+sayDate(fromKey(booking.date))+' a las '+sayTime(booking.min):'';"),
    ("$('bk-tag').textContent=ASK?'Request sent':'Preview, not sent';", "$('bk-tag').textContent=ASK?'Solicitud enviada':'Vista previa, no enviada';"),
    ("var rows=[['Name',booking.name]];", "var rows=[['Nombre',booking.name]];"),
    ("rows.push(['Business',booking.biz]);", "rows.push(['Negocio',booking.biz]);"),
    ("rows.push(['Email',booking.email]);", "rows.push(['Correo',booking.email]);"),
    ("rows.push(['Phone',booking.phone]);", "rows.push(['Teléfono',booking.phone]);"),
    ("rows.push(['About',booking.services.join(', ')]);", "rows.push(['Sobre',booking.services.join(', ')]);"),
    ("rows.push(['What’s getting in your way',booking.note]);", "rows.push(['Qué te está frenando',booking.note]);"),
    ("rows.push(['Your cart',booking.list.join('; ')]);", "rows.push(['Tu carrito',booking.list.join('; ')]);"),
    ("$('bk-copy').textContent='Copy the details';", "$('bk-copy').textContent='Copiar los datos';"),
    ("$('tz').textContent='Times are shown in your time zone'+(zone?' ('+zoneName+')':'')+'. We confirm by reply.';",
     "$('tz').textContent='Los horarios se muestran en tu zona horaria'+(zone?' ('+zoneName+')':'')+'. Confirmamos al responderte.';"),
]
SCRIPT_MISSED = []


def translate_shell(page):
    """shell.html in Spanish: the text of each tag and the translatable attributes, then the script's own text."""
    head, sep, rest = page.partition("<body")
    head = head.replace("<title>Impact Business Solutions</title>", "<title>Impact Business Solutions · Español</title>")
    for attr in ("content",):
        head = re.sub(rf'({attr}=")([^"]*)(")', lambda m: m.group(1) + _attr(m.group(2)) + m.group(3), head)

    parts = re.split(r"(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<svg\b.*?</svg>)", rest, flags=re.S)
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            if part.startswith("<script") and "'use strict'" in part:
                part = _script(part)
            out.append(part)
            continue
        part = re.sub(r">([^<>]+)<", lambda m: ">" + _text(m.group(1)) + "<", part)
        part = re.sub(r'\b(aria-label|placeholder|title|alt|data-on|data-off)="([^"]*)"',
                      lambda m: f'{m.group(1)}="{_attr(m.group(2))}"', part)
        out.append(part)
    return head + sep + "".join(out)


def _text(raw):
    t = re.sub(r"\s+", " ", raw).strip()
    if not t or t in KEEP or not re.search(r"[A-Za-z]{2}", t) or re.fullmatch(r"(\{\{[A-Z_]+\}\}\s*)+", t):
        return raw
    if t not in TEXT:
        warn(f"page text not translated: {t[:80]!r}")
        return raw
    lead = raw[:len(raw) - len(raw.lstrip())]
    trail = raw[len(raw.rstrip()):]
    return lead + TEXT[t] + trail


def _attr(value):
    if value in TEXT:
        return TEXT[value]
    if re.search(r"[A-Za-z]{3} [A-Za-z]", value) and "{{" not in value[:2] and value not in KEEP:
        warn(f"attribute not translated: {value[:80]!r}")
    return value


def _script(js):
    for en, es in SCRIPT:
        if en not in js:
            SCRIPT_MISSED.append(en[:90])
            continue
        js = js.replace(en, es)
    return js


# ---------- Checks ----------

ENGLISH = re.compile(r"\b(the|your|you|and|with|this|that|what|from|services?|order|month|bundle|cart)\b", re.I)


def check_page(page):
    """List English left in the visible text of the finished Spanish page (names excepted)."""
    body = page[page.index("<body"):]
    body = re.sub(r"<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>", "", body, flags=re.S)
    for node in sorted({re.sub(r"\s+", " ", t).strip() for t in re.findall(r">([^<>]+)<", body)}):
        if node and node not in KEEP and ENGLISH.search(node) and not re.search(r"[áéíóúñ¿¡]", node):
            warn(f"English left on the Spanish page: {node[:80]!r}")


def report():
    for m in sorted(MISSED):
        warn(f"build text not translated: {m[:80]!r}")
    for m in SCRIPT_MISSED:
        warn(f"script text not found (shell.html changed?): {m!r}")
    for w in WARN:
        print("es: " + w, file=sys.stderr)
    print(f"es: {len(WARN)} warning(s)", file=sys.stderr)
    if WARN and "--strict" in sys.argv:
        sys.exit(1)

