# Senza Fretta — Сайт ресторана премиум-класса

## Описание
Полноценный сайт итальянского ресторана с бронированием столиков, онлайн-заказом еды с оплатой через Stripe, личным кабинетом и админ-панелью.

## Функционал
- Главная страница с контактами и обратной связью
- Меню блюд (управление через админку)
- Бронирование столиков с проверкой доступности
- Онлайн-заказ еды (корзина, доставка/самовывоз, оплата Stripe)
- Кастомная авторизация по email
- Личный кабинет (просмотр/отмена бронирований и заказов)
- Админка для управления всем контентом

## Технологии
- Django 5+
- PostgreSQL
- Stripe для оплаты
- Tailwind-подобный CSS (свой дизайн)
- Poetry для зависимостей

## Установка

1. Клонировать репозиторий
   ```bash
   git clone <your-repo>
   cd qualification

Установить Poetry и зависимостиBashpip install poetry
poetry install
Миграции и суперпользовательBashpoetry run python manage.py migrate
poetry run python manage.py createsuperuser
ЗапускBashpoetry run python manage.py runserver

Docker
Bashdocker-compose up --build
Доступ: http://localhost:8000
Админка: /admin
Автор
MrchknRV — дипломный проект 2026