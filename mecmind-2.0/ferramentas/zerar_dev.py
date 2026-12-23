#!/usr/bin/env python3
"""Mostra o banco configurado no settings.py do v1 e, só se confirmado, APAGA TUDO dele.

Rode na raiz do repositório, com o venv do v1 ativo:
    python3 mecmind-2.0/ferramentas/zerar_dev.py                      # só mostra, não muda nada
    python3 mecmind-2.0/ferramentas/zerar_dev.py --apagar HOST        # apaga os schemas public e mecmind
Nunca imprime usuário nem senha.
"""
import argparse
import runpy
import sys
from pathlib import Path

SCHEMAS = ('public', 'mecmind')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--settings', default=str(Path(__file__).resolve().parents[2] / 'mecmind' / 'settings.py'))
    ap.add_argument('--banco', default='default', help='nome em DATABASES')
    ap.add_argument('--apagar', metavar='HOST', help='repita o host mostrado para confirmar')
    a = ap.parse_args()

    bancos = runpy.run_path(a.settings)['DATABASES']
    print('Bancos no settings:', ', '.join(bancos))
    cfg = bancos[a.banco]
    if 'postgresql' not in cfg.get('ENGINE', ''):
        sys.exit(f'"{a.banco}" não é PostgreSQL ({cfg.get("ENGINE")}). Nada foi feito.')

    try:
        import psycopg as driver
    except ImportError:
        import psycopg2 as driver
    host = cfg.get('HOST') or 'localhost'
    con = driver.connect(host=host, port=cfg.get('PORT') or 5432, dbname=cfg['NAME'], user=cfg.get('USER'),
                         password=cfg.get('PASSWORD'), **cfg.get('OPTIONS', {}))
    try:
        cur = con.cursor()
        print(f'Host: {host}\nBanco: {cfg["NAME"]}')
        cur.execute('select table_schema, table_name from information_schema.tables '
                    'where table_schema in (%s, %s) order by 1, 2', SCHEMAS)
        for schema, tabela in cur.fetchall():
            cur.execute('select count(*) from "%s"."%s"' % (schema, tabela.replace('"', '""')))
            print(f'  {schema}.{tabela}: {cur.fetchone()[0]} linha(s)')

        if a.apagar is None:
            print(f'\nNada foi apagado. Confira se é o DEV. Para apagar: --apagar {host}')
            return
        if a.apagar != host:
            sys.exit('O host digitado não confere. Nada foi apagado.')
        for schema in SCHEMAS:
            cur.execute(f'drop schema if exists {schema} cascade')
        cur.execute('create schema public')
        con.commit()
        print('\nBanco zerado.')
    finally:
        con.close()


if __name__ == '__main__':
    main()
