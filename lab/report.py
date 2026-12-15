import argparse

import psycopg


def main():
    parser = argparse.ArgumentParser(description="Звіт за дзвінками клієнта.")
    parser.add_argument("customer")
    args = parser.parse_args()

    with psycopg.connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT c.name, COUNT(a.id), COALESCE(SUM(a.seconds), 0)
                FROM customers AS c
                LEFT JOIN calls AS a ON a.customer_id = c.id
                WHERE c.name = %s
                GROUP BY c.id, c.name
                """,
                (args.customer,),
            )
            row = cursor.fetchone()
    if row is None:
        print("Клієнта не знайдено")
        return
    name, count, seconds = row
    print(f"{name}: {count} дзвінків, {seconds} секунд")


if __name__ == "__main__":
    main()
