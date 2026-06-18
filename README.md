# Calculadora de consola

Calculadora aritmética mínima en Python para sumar, restar, multiplicar y dividir.

## Interfaz gráfica

También tienes una versión gráfica en navegador con Flask:

```bash
python app.py
```

Después abre http://127.0.0.1:8000

Al arrancar, intenta abrir la pestaña automáticamente.

## Integrales

La calculadora también permite integrales definidas con la expresión en `x`.

Ejemplo:

```bash
python main.py
```

En el menú interactivo elige `5` para integral definida. En la interfaz web usa la sección "Integral definida".

## Uso

Modo interactivo:

```bash
python main.py
```

Verás un menú simple para elegir la operación y escribir los números.

Modo por argumentos:

```bash
python main.py 2 + 3
python main.py 10 / 2
```

## Reglas

- Operaciones soportadas: `+`, `-`, `*`, `/`
- La división entre cero devuelve error
- Los valores deben ser numéricos
- En modo interactivo, `5` sale de la aplicación