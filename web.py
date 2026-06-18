from __future__ import annotations

import webbrowser

from flask import Flask, render_template_string, request

from main import calculate, format_number, integrate, parse_number


app = Flask(__name__)


PAGE = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Calculadora</title>
  <style>
    :root {
      color-scheme: dark;
      --bg1: #0f172a;
      --bg2: #111827;
      --panel: rgba(15, 23, 42, 0.82);
      --border: rgba(148, 163, 184, 0.18);
      --text: #e5e7eb;
      --muted: #94a3b8;
      --danger: #fb7185;
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, rgba(56, 189, 248, 0.22), transparent 32%),
        radial-gradient(circle at bottom right, rgba(34, 197, 94, 0.18), transparent 28%),
        linear-gradient(160deg, var(--bg1), var(--bg2));
    }

    .app {
      width: min(92vw, 520px);
      padding: 22px;
      border: 1px solid var(--border);
      border-radius: 28px;
      background: var(--panel);
      box-shadow: 0 30px 80px rgba(15, 23, 42, 0.45);
      backdrop-filter: blur(16px);
    }

    .title { margin: 0 0 8px; font-size: 1.6rem; }
    .subtitle { margin: 0 0 18px; color: var(--muted); font-size: 0.95rem; }

    .screen {
      border: 1px solid var(--border);
      border-radius: 22px;
      padding: 18px;
      background: rgba(15, 23, 42, 0.7);
      margin-bottom: 16px;
    }

    .row { display: grid; gap: 10px; margin-bottom: 12px; }
    .row.two { grid-template-columns: 1fr 1fr; }

    label {
      display: block;
      font-size: 0.82rem;
      color: var(--muted);
      margin-bottom: 6px;
    }

    input, button {
      width: 100%;
      border: 1px solid var(--border);
      border-radius: 16px;
      background: rgba(15, 23, 42, 0.78);
      color: var(--text);
      font: inherit;
      padding: 14px 16px;
      outline: none;
    }

    input:focus {
      border-color: rgba(56, 189, 248, 0.55);
      box-shadow: 0 0 0 4px rgba(56, 189, 248, 0.12);
    }

    .buttons {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin-top: 14px;
    }

    button {
      cursor: pointer;
      transition: transform 0.14s ease, border-color 0.14s ease, background 0.14s ease;
    }

    button:hover { transform: translateY(-1px); }

    .op { background: rgba(56, 189, 248, 0.14); }
    .op.active { outline: 2px solid rgba(56, 189, 248, 0.5); }
    .clear { background: rgba(251, 113, 133, 0.14); }
    .equal { background: rgba(34, 197, 94, 0.18); }

    .result {
      min-height: 58px;
      display: grid;
      align-items: center;
      padding: 16px 18px;
      border-radius: 18px;
      border: 1px solid var(--border);
      background: rgba(2, 6, 23, 0.34);
      font-size: 1.4rem;
    }

    .message {
      margin-top: 12px;
      color: var(--muted);
      min-height: 22px;
      font-size: 0.92rem;
    }

    .error { color: var(--danger); }
    .hint { margin-top: 8px; color: var(--muted); font-size: 0.84rem; }
    .section-title {
      margin: 4px 0 12px;
      font-size: 1rem;
      color: var(--text);
    }
  </style>
</head>
<body>
  <main class="app">
    <h1 class="title">Calculadora</h1>
    <p class="subtitle">Operaciones básicas e integrales definidas.</p>

    <form class="screen" method="post" action="/">
      <input type="hidden" id="operator" name="operator" value="{{ operator }}">

      <div class="row two">
        <div>
          <label for="left">Número 1</label>
          <input id="left" name="left" type="text" inputmode="decimal" placeholder="Ej. 12.5" value="{{ left }}">
        </div>
        <div>
          <label for="right">Número 2</label>
          <input id="right" name="right" type="text" inputmode="decimal" placeholder="Ej. 4" value="{{ right }}">
        </div>
      </div>

      <div class="buttons">
        <button class="op {% if operator == '+' %}active{% endif %}" type="button" data-op="+">Suma</button>
        <button class="op {% if operator == '-' %}active{% endif %}" type="button" data-op="-">Resta</button>
        <button class="op {% if operator == '*' %}active{% endif %}" type="button" data-op="*">Multiplica</button>
        <button class="op {% if operator == '/' %}active{% endif %}" type="button" data-op="/">Divide</button>
        <button class="clear" type="submit" name="action" value="clear">C</button>
        <button type="button" id="swap">⇄</button>
        <button class="equal" type="submit" name="action" value="calculate">=</button>
        <button type="button" id="copy">Copiar</button>
      </div>

      <div class="message {% if error %}error{% endif %}" id="message">{{ message }}</div>
      <div class="result" id="result">{{ result }}</div>
      <div class="hint">La operación se selecciona con los botones de arriba. Después pulsa = para calcular.</div>
    </form>

    <form class="screen" method="post" action="/">
      <h2 class="section-title">Integral definida</h2>
      <input type="hidden" name="action" value="integrate">

      <div class="row">
        <div>
          <label for="integral_expression">Expresión en x</label>
          <input id="integral_expression" name="integral_expression" type="text" placeholder="Ej. x**2 + 1" value="{{ integral_expression }}">
        </div>
      </div>

      <div class="row two">
        <div>
          <label for="integral_lower">Límite inferior</label>
          <input id="integral_lower" name="integral_lower" type="text" inputmode="decimal" placeholder="Ej. 0" value="{{ integral_lower }}">
        </div>
        <div>
          <label for="integral_upper">Límite superior</label>
          <input id="integral_upper" name="integral_upper" type="text" inputmode="decimal" placeholder="Ej. 1" value="{{ integral_upper }}">
        </div>
      </div>

      <div class="buttons">
        <button class="equal" type="submit">Calcular integral</button>
      </div>

      <div class="hint">Se usa integración numérica por trapecios. Puedes escribir x, pi, e y funciones como sin(x).</div>
    </form>
  </main>

  <script>
    const left = document.getElementById('left');
    const right = document.getElementById('right');
    const operator = document.getElementById('operator');
    const result = document.getElementById('result');
    const message = document.getElementById('message');

    function updateOperatorState() {
      document.querySelectorAll('button[data-op]').forEach((button) => {
        button.classList.toggle('active', button.dataset.op === operator.value);
      });
    }

    document.querySelectorAll('button[data-op]').forEach((button) => {
      button.addEventListener('click', () => {
        operator.value = button.dataset.op;
        updateOperatorState();
        const labels = { '+': 'suma', '-': 'resta', '*': 'multiplicación', '/': 'división' };
        message.textContent = `Operación seleccionada: ${labels[operator.value]}`;
        message.classList.remove('error');
      });
    });

    document.getElementById('swap').addEventListener('click', () => {
      const temp = left.value;
      left.value = right.value;
      right.value = temp;
      message.textContent = 'Valores intercambiados.';
      message.classList.remove('error');
    });

    document.getElementById('copy').addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(result.textContent);
        message.textContent = 'Resultado copiado al portapapeles.';
        message.classList.remove('error');
      } catch (error) {
        message.textContent = 'No se pudo copiar el resultado.';
        message.classList.add('error');
      }
    });

    [left, right].forEach((input) => {
      input.addEventListener('keydown', (event) => {
        if (event.key === 'Enter') {
          event.preventDefault();
          event.target.form.requestSubmit();
        }
      });
    });

    updateOperatorState();
  </script>
</body>
</html>
"""


def build_context(
    left_value: str = "0",
    right_value: str = "0",
    operator: str = "+",
    result: str = "0",
    message: str = "",
    error: bool = False,
    integral_expression: str = "x**2",
    integral_lower: str = "0",
    integral_upper: str = "1",
) -> dict[str, object]:
    return {
        "left": left_value,
        "right": right_value,
        "operator": operator if operator in {"+", "-", "*", "/"} else "+",
        "result": result,
        "message": message,
        "error": error,
        "integral_expression": integral_expression,
        "integral_lower": integral_lower,
        "integral_upper": integral_upper,
    }


@app.route("/", methods=["GET", "POST"])
def index() -> str:
    context = build_context()

    if request.method == "POST":
        action = request.form.get("action", "calculate")
        operator = request.form.get("operator", "+")
        left_value = request.form.get("left", "0")
        right_value = request.form.get("right", "0")
        integral_expression = request.form.get("integral_expression", "x**2")
        integral_lower = request.form.get("integral_lower", "0")
        integral_upper = request.form.get("integral_upper", "1")

        if action == "clear":
            context = build_context(
                integral_expression=integral_expression,
                integral_lower=integral_lower,
                integral_upper=integral_upper,
            )
        elif action == "integrate":
            try:
                lower = parse_number(integral_lower)
                upper = parse_number(integral_upper)
                calculated = integrate(integral_expression, lower, upper)
                context = build_context(
                    left_value=left_value,
                    right_value=right_value,
                    operator=operator,
                    result=format_number(calculated),
                    message="Integral calculada correctamente.",
                    error=False,
                    integral_expression=integral_expression,
                    integral_lower=integral_lower,
                    integral_upper=integral_upper,
                )
            except (ValueError, ZeroDivisionError) as error:
                context = build_context(
                    left_value=left_value,
                    right_value=right_value,
                    operator=operator,
                    result="Error",
                    message=str(error),
                    error=True,
                    integral_expression=integral_expression,
                    integral_lower=integral_lower,
                    integral_upper=integral_upper,
                )
        else:
            try:
                left_number = parse_number(left_value)
                right_number = parse_number(right_value)
                calculated = calculate(left_number, operator, right_number)
                context = build_context(
                    left_value=left_value,
                    right_value=right_value,
                    operator=operator,
                    result=format_number(calculated),
                    message="Operación realizada correctamente.",
                    error=False,
                    integral_expression=integral_expression,
                    integral_lower=integral_lower,
                    integral_upper=integral_upper,
                )
            except (ValueError, ZeroDivisionError) as error:
                context = build_context(
                    left_value=left_value,
                    right_value=right_value,
                    operator=operator,
                    result="Error",
                    message=str(error),
                    error=True,
                    integral_expression=integral_expression,
                    integral_lower=integral_lower,
                    integral_upper=integral_upper,
                )

    return render_template_string(PAGE, **context)


def main() -> None:
    url = "http://127.0.0.1:8000"
    print(f"Calculadora web en {url}")
    webbrowser.open_new_tab(url)
    app.run(host="0.0.0.0", port=8000, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
