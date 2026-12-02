/* Editor de fotos para órdenes de fijación (control add-in de Business Central).
   Lápiz, flecha, texto, deshacer y guardado en JPEG. Lógica portada de Dosiers. */
(function () {
    var MAX_LADO = 1600;
    var MAX_HISTORIAL = 20;

    var canvas = null;
    var ctx = null;
    var colorInput = null;
    var grosorInput = null;
    var botones = {};
    var textoActivo = null;
    var estado = { herramienta: 'lapiz', dibujando: false, inicio: null, ultimo: null, historial: [] };

    function enviar(evento, args) {
        if (window.Microsoft && Microsoft.Dynamics && Microsoft.Dynamics.NAV) {
            Microsoft.Dynamics.NAV.InvokeExtensibilityMethod(evento, args);
        }
    }

    function crearInterfaz() {
        var estilo = document.createElement('style');
        estilo.textContent = [
            'html,body{margin:0;height:100%;font-family:"Segoe UI",sans-serif;background:#f3f4f6;overflow:hidden}',
            'body{display:flex;flex-direction:column}',
            '#barra{flex:none;display:flex;gap:6px;align-items:center;flex-wrap:wrap;padding:6px;background:#17324d;color:#fff}',
            '#barra button{border:1px solid #6b8299;background:#23486b;color:#fff;padding:5px 10px;border-radius:4px;cursor:pointer}',
            '#barra button.activo{background:#f0a500;color:#17324d;border-color:#f0a500}',
            '#barra label{font-size:12px;display:flex;align-items:center;gap:4px}',
            '#area{flex:1 1 auto;min-height:0;overflow:auto;text-align:center;padding:8px;box-sizing:border-box}',
            '#lienzo{max-width:100%;height:auto;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.3);cursor:crosshair;touch-action:none}',
            '#texto{position:fixed;font:bold 16px "Segoe UI",sans-serif;padding:2px 4px;border:1px solid #17324d;z-index:10;background:#fff}'
        ].join('');
        document.head.appendChild(estilo);

        var barra = document.createElement('div');
        barra.id = 'barra';
        barra.innerHTML =
            '<button id="btnLapiz" class="activo">L&aacute;piz</button>' +
            '<button id="btnFlecha">Flecha</button>' +
            '<button id="btnTexto">Texto</button>' +
            '<button id="btnDeshacer">Deshacer</button>' +
            '<label>Color <input id="color" type="color" value="#e02020"></label>' +
            '<label>Grosor <input id="grosor" type="range" min="2" max="14" value="6"></label>';
        document.body.appendChild(barra);

        var area = document.createElement('div');
        area.id = 'area';
        canvas = document.createElement('canvas');
        canvas.id = 'lienzo';
        area.appendChild(canvas);
        document.body.appendChild(area);

        ctx = canvas.getContext('2d');
        colorInput = document.getElementById('color');
        grosorInput = document.getElementById('grosor');
        botones.lapiz = document.getElementById('btnLapiz');
        botones.flecha = document.getElementById('btnFlecha');
        botones.texto = document.getElementById('btnTexto');

        botones.lapiz.onclick = function () { fijarHerramienta('lapiz'); };
        botones.flecha.onclick = function () { fijarHerramienta('flecha'); };
        botones.texto.onclick = function () { fijarHerramienta('texto'); };
        document.getElementById('btnDeshacer').onclick = deshacer;

        canvas.addEventListener('pointerdown', inicioTrazo);
        canvas.addEventListener('pointermove', moverTrazo);
        window.addEventListener('pointerup', finTrazo);
        canvas.addEventListener('pointercancel', finTrazo);

        lienzoEnBlanco(1200, 900);
    }

    function fijarHerramienta(nombre) {
        confirmarTexto();
        estado.herramienta = nombre;
        botones.lapiz.classList.toggle('activo', nombre === 'lapiz');
        botones.flecha.classList.toggle('activo', nombre === 'flecha');
        botones.texto.classList.toggle('activo', nombre === 'texto');
    }

    function punto(ev) {
        var r = canvas.getBoundingClientRect();
        return {
            x: (ev.clientX - r.left) * canvas.width / r.width,
            y: (ev.clientY - r.top) * canvas.height / r.height
        };
    }

    function aplicarEstiloTrazo() {
        ctx.strokeStyle = colorInput.value;
        ctx.fillStyle = colorInput.value;
        ctx.lineWidth = Number(grosorInput.value);
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
    }

    function guardarHistorial() {
        estado.historial.push(canvas.toDataURL('image/png'));
        if (estado.historial.length > MAX_HISTORIAL) estado.historial.shift();
    }

    function deshacer() {
        confirmarTexto();
        if (!estado.historial.length) return;
        var anterior = estado.historial.pop();
        var img = new Image();
        img.onload = function () {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        };
        img.src = anterior;
    }

    function inicioTrazo(ev) {
        if (ev.pointerType === 'mouse' && ev.button !== 0) return;
        ev.preventDefault();
        var p = punto(ev);

        if (estado.herramienta === 'texto') {
            abrirTexto(p, ev);
            return;
        }

        confirmarTexto();
        guardarHistorial();
        estado.dibujando = true;
        estado.inicio = p;
        estado.ultimo = p;

        if (estado.herramienta === 'lapiz') {
            aplicarEstiloTrazo();
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(p.x, p.y);
            ctx.stroke();
        }
    }

    function moverTrazo(ev) {
        if (!estado.dibujando || estado.herramienta !== 'lapiz') return;
        ev.preventDefault();
        var p = punto(ev);
        aplicarEstiloTrazo();
        ctx.beginPath();
        ctx.moveTo(estado.ultimo.x, estado.ultimo.y);
        ctx.lineTo(p.x, p.y);
        ctx.stroke();
        estado.ultimo = p;
    }

    function finTrazo(ev) {
        if (!estado.dibujando) return;
        estado.dibujando = false;
        if (estado.herramienta === 'flecha') {
            var p = punto(ev);
            var distancia = Math.hypot(p.x - estado.inicio.x, p.y - estado.inicio.y);
            if (distancia > 5) {
                aplicarEstiloTrazo();
                dibujarFlecha(estado.inicio, p);
            }
        }
    }

    function dibujarFlecha(desde, hasta) {
        var cabeza = Math.max(18, Number(grosorInput.value) * 4);
        var angulo = Math.atan2(hasta.y - desde.y, hasta.x - desde.x);
        ctx.beginPath();
        ctx.moveTo(desde.x, desde.y);
        ctx.lineTo(hasta.x, hasta.y);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(hasta.x, hasta.y);
        ctx.lineTo(hasta.x - cabeza * Math.cos(angulo - Math.PI / 6), hasta.y - cabeza * Math.sin(angulo - Math.PI / 6));
        ctx.lineTo(hasta.x - cabeza * Math.cos(angulo + Math.PI / 6), hasta.y - cabeza * Math.sin(angulo + Math.PI / 6));
        ctx.closePath();
        ctx.fill();
    }

    function abrirTexto(p, ev) {
        confirmarTexto();
        var input = document.createElement('input');
        input.type = 'text';
        input.id = 'texto';
        input.style.left = ev.clientX + 'px';
        input.style.top = ev.clientY + 'px';
        input.style.color = colorInput.value;
        document.body.appendChild(input);
        textoActivo = { input: input, punto: p };
        input.focus();
        input.addEventListener('keydown', function (e) {
            if (e.key === 'Enter') { e.preventDefault(); confirmarTexto(); }
            else if (e.key === 'Escape') { e.preventDefault(); cancelarTexto(); }
        });
        input.addEventListener('blur', confirmarTexto);
    }

    function confirmarTexto() {
        var t = textoActivo;
        if (!t) return;
        textoActivo = null;
        var valor = t.input.value.trim();
        t.input.remove();
        if (!valor) return;
        guardarHistorial();
        ctx.fillStyle = colorInput.value;
        ctx.font = 'bold ' + Math.max(22, Number(grosorInput.value) * 6) + 'px "Segoe UI", sans-serif';
        ctx.fillText(valor, t.punto.x, t.punto.y);
    }

    function cancelarTexto() {
        var t = textoActivo;
        if (!t) return;
        textoActivo = null;
        t.input.remove();
    }

    function lienzoEnBlanco(ancho, alto) {
        canvas.width = ancho;
        canvas.height = alto;
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, ancho, alto);
    }

    window.CargarImagen = function (base64, extension) {
        cancelarTexto();
        estado.historial = [];
        var datos = String(base64 || '');
        var pos = datos.indexOf('base64,');
        if (pos >= 0) datos = datos.substring(pos + 7);
        if (!datos) {
            lienzoEnBlanco(1200, 900);
            return;
        }
        var mime = String(extension || '').toLowerCase() === 'png' ? 'image/png' : 'image/jpeg';
        var img = new Image();
        img.onload = function () {
            var escala = Math.min(1, MAX_LADO / Math.max(img.naturalWidth, img.naturalHeight));
            canvas.width = Math.round(img.naturalWidth * escala);
            canvas.height = Math.round(img.naturalHeight * escala);
            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        };
        img.onerror = function () {
            enviar('ErrorEditor', ['No se pudo abrir la foto para editarla.']);
        };
        img.src = 'data:' + mime + ';base64,' + datos;
    };

    window.Guardar = function () {
        confirmarTexto();
        try {
            var url = canvas.toDataURL('image/jpeg', 0.9);
            enviar('ImagenGuardada', [url.substring(url.indexOf(',') + 1)]);
        } catch (e) {
            enviar('ErrorEditor', ['No se pudo generar la imagen: ' + e]);
        }
    };

    function iniciar() {
        crearInterfaz();
        enviar('ControlReady', []);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', iniciar);
    } else {
        iniciar();
    }
})();
