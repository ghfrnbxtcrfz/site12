import math

from django.shortcuts import render, redirect
from .models import CalculationHistory


TASKS = {
    'systems': {
        'title': 'Системы линейных уравнений',
        'description': 'Решение систем двух линейных уравнений с двумя неизвестными.',
    },
    'geometry': {
        'title': 'Геометрические вычисления',
        'description': 'Вычисление площади и периметра геометрических фигур.',
    },
    'percentages': {
        'title': 'Проценты и финансы',
        'description': 'Вычисление процентов и изменение чисел на заданный процент.',
    },
    'derivatives': {
        'title': 'Производная и функции',
        'description': 'Нахождение производной многочлена и её значения в точке.',
    },
}


def number(request, name):
    value = request.POST.get(name, '').strip().replace(',', '.')

    if not value:
        raise ValueError('Заполните все поля.')

    return float(value)


def fmt(value):
    if isinstance(value, float):
        if math.isclose(value, round(value), abs_tol=1e-10):
            return str(round(value))
        return f'{value:.2f}'

    return str(value)


def make_result(rows):
    return [
        {'label': label, 'value': fmt(value)}
        for label, value in rows
    ]


def home(request):
    tasks = [
        {'slug': slug, **task}
        for slug, task in TASKS.items()
    ]

    return render(request, 'tasks/list.html', {
        'tasks': tasks
    })


def save_calculation(request, task, result):
    input_data = {
        key: value
        for key, value in request.POST.items()
        if key != 'csrfmiddlewaretoken'
    }

    CalculationHistory.objects.create(
        task=task['title'],
        input_data=input_data,
        result=result
    )


def task_detail(request, slug):
    task = TASKS.get(slug)

    if task is None:
        return render(request, 'tasks/detail.html', {
            'task': {
                'title': 'Страница не найдена',
                'description': 'Такого раздела не существует.',
            },
            'slug': slug,
            'result': None,
            'error': None,
        })

    result = None
    error = None

    if request.method == 'POST':
        try:

            # Системы линейных уравнений
            if slug == 'systems':
                a1 = number(request, 'a1')
                b1 = number(request, 'b1')
                c1 = number(request, 'c1')

                a2 = number(request, 'a2')
                b2 = number(request, 'b2')
                c2 = number(request, 'c2')

                determinant = a1 * b2 - a2 * b1
                dx = c1 * b2 - c2 * b1
                dy = a1 * c2 - a2 * c1

                if not math.isclose(determinant, 0, abs_tol=1e-10):
                    x = dx / determinant
                    y = dy / determinant

                    result = make_result([
                        ('x', x),
                        ('y', y),
                        ('Вывод', 'Система имеет единственное решение.'),
                    ])

                elif (
                    math.isclose(dx, 0, abs_tol=1e-10)
                    and math.isclose(dy, 0, abs_tol=1e-10)
                ):
                    result = make_result([
                        ('Вывод', 'Система имеет бесконечно много решений.'),
                    ])

                else:
                    result = make_result([
                        ('Вывод', 'Система не имеет решений.'),
                    ])

            # Геометрические вычисления
            elif slug == 'geometry':
                shape = request.POST.get('shape', 'rectangle')

                if shape == 'rectangle':
                    length = number(request, 'length')
                    width = number(request, 'width')

                    if length <= 0 or width <= 0:
                        raise ValueError('Размеры должны быть положительными.')

                    result = make_result([
                        ('Фигура', 'Прямоугольник'),
                        ('Площадь', length * width),
                        ('Периметр', 2 * (length + width)),
                    ])

                elif shape == 'circle':
                    radius = number(request, 'radius')

                    if radius <= 0:
                        raise ValueError('Радиус должен быть положительным.')

                    result = make_result([
                        ('Фигура', 'Круг'),
                        ('Площадь', math.pi * radius ** 2),
                        ('Длина окружности', 2 * math.pi * radius),
                    ])

                else:
                    raise ValueError('Выберите геометрическую фигуру.')

            # Проценты и финансы
            elif slug == 'percentages':
                value = number(request, 'number')
                percent = number(request, 'percent')
                operation = request.POST.get('operation', 'find')

                if operation == 'find':
                    answer = value * percent / 100
                    operation_name = 'Процент от числа'

                elif operation == 'increase':
                    answer = value * (1 + percent / 100)
                    operation_name = 'Число после увеличения'

                elif operation == 'decrease':
                    answer = value * (1 - percent / 100)
                    operation_name = 'Число после уменьшения'

                else:
                    raise ValueError('Выберите действие.')

                result = make_result([
                    ('Операция', operation_name),
                    ('Результат', answer),
                ])

            # Производная и функции
            elif slug == 'derivatives':
                a = number(request, 'a')
                b = number(request, 'b')
                c = number(request, 'c')
                d = number(request, 'd')
                x = number(request, 'x')

                derivative_value = 3 * a * x ** 2 + 2 * b * x + c

                derivative = (
                    f'{fmt(3 * a)}x² + {fmt(2 * b)}x + {fmt(c)}'
                )

                result = make_result([
                    ('Исходная функция',
                     f'f(x) = {fmt(a)}x³ + {fmt(b)}x² + {fmt(c)}x + {fmt(d)}'),
                    ('Производная', f"f'(x) = {derivative}"),
                    ('Заданная точка', f'x = {fmt(x)}'),
                    ('Значение производной в точке', derivative_value),
                ])

            if result is not None:
                save_calculation(request, task, result)

        except (ValueError, TypeError, ZeroDivisionError) as e:
            error = str(e)

    return render(request, 'tasks/detail.html', {
        'task': task,
        'slug': slug,
        'result': result,
        'error': error,
    })


def history(request):
    records = CalculationHistory.objects.all()

    return render(request, 'tasks/history.html', {
        'records': records
    })


def delete_history(request, record_id):
    if request.method == 'POST':
        CalculationHistory.objects.filter(id=record_id).delete()

    return redirect('history')