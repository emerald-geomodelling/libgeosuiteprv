from os.path import splitext, basename
from itertools import count
import numpy as np
import datetime
import time
import pandas as pd
import warnings
import zipfile
import codecs
import os
import io
import logging

logger = logging.getLogger(__name__)


def _parse_date(value):
    if not value or value == "-":
        return np.nan

    # Only accept complete dates so partial values don't acquire a month or day.
    formats = ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y")
    if len(value) == 8 and value.isdigit():
        formats = ("%Y%m%d",)
    for fmt in formats:
        try:
            return pd.Timestamp(datetime.datetime.strptime(value, fmt))
        except ValueError:
            continue
    return value


def parse(input_filename, borehole_id=None):
    if borehole_id is None:
        if isinstance(input_filename, str):
            borehole_id = input_filename.split("/")[-1].split(".", 1)[0]

    df = pd.DataFrame()
    comment_list = []
    if isinstance(input_filename, str):
        with open(input_filename, 'r', encoding='iso8859_10') as f:
            lines = f.readlines()
    else:
        lines = codecs.getreader('utf8')(input_filename, errors='ignore').readlines()

    firstline_list = lines[0].split()
    date = firstline_list[2] if len(firstline_list) > 2 else None

    main = [{'date': _parse_date(date),
             "method_code": "core_sampling",
             "investigation_point": borehole_id
    }]

    for l in lines[2:-1]:
        values = l[:-1].split()
        if '?' in values:
            index = values.index('?')
            values[index] = 0
        if l[0]=='*':
            break
        tube = values[0]
        data_str = values[1:12]
        data_num = np.array(data_str, dtype=float)
        comments = ' '.join(values[12:])
        data_series = pd.Series([tube]+list(data_num))
        # DataFrame.append was removed in pandas 2.0; concat of the transposed row is the
        # replacement. ignore_index=True was already set, so the 0..n-1 row index and the
        # 0..11 integer column labels the rename below relies on are unchanged.
        df = pd.concat([df, data_series.to_frame().T], ignore_index=True)
        comment_list.append(comments)
    df.loc[:,'comments'] = comment_list
    df = df.astype({ 1:'int32'})

    df = df.replace(0,np.nan).rename(columns={
        0:'tube',
        2:'depth',
        3:'water_content_%',
        8:'cu_kpa_undrained_shear_strength',
        10:'unit_weight_kn_m3',
        4:'plastic_limit',
        5:'liquid_limit',
        6:'cufc',
        7:'curfc',
    })

    return [{"main": main,
             "data": df}]
