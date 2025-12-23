#!/usr/bin/env python3

import pandas as pd
from sys import stdin, argv
from itertools import dropwhile, takewhile, islice

THRESHOLD = '01:00:00'

def parse_table_lines(table_lines):
    ignored_columns = ['Horário de entrada', 'Horário de saída', 'Bate-papo',
                       'Resposta a enquetes', 'Levantar a mão', 'Falas']
    next(table_lines)
    title_line = next(table_lines)
    next(table_lines)

    titles = [title.strip() for title in title_line.split('|')][1:-1]

    content_lines = takewhile(lambda s: s.startswith('|'), table_lines)
    values = [
        [value.strip() for value in row.split('|')][1:-1]
        for row in content_lines
    ]

    df = (
        pd.DataFrame(values, columns=titles)
        .assign(**{
            'Tempo falando': lambda df: df['Tempo falando'].apply(pd.Timedelta),
            'Duração': lambda df: df['Duração'].apply(pd.Timedelta)
        })
        .drop(columns=ignored_columns)
    )

    return df.groupby('Nome').sum()

def attendance(activity_df, threshold):
    threshold = pd.Timedelta(threshold)
    return (
        activity_df.assign(**{
            'Presente': lambda df: df['Duração'] >= threshold
        })
    )[['Presente']]

def main(input_path=None):
    input_file = open(input_path) if input_path is not None else stdin
    lines = map(str.strip, input_file)

    table_lines = dropwhile(lambda s: not s.startswith('Atividade'), lines)
    table_lines = takewhile(bool, table_lines)
    next(table_lines)
    activity_df = parse_table_lines(table_lines)
    attendance_df = attendance(activity_df, '02:00:00')
    print(attendance_df)

    input_file.close()

if __name__ == '__main__':
    _, *args = argv
    main(*args)
