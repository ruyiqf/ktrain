#coding:utf-8
import os
import sys
import numpy as np
import click
import talib
import datetime
import pandas as pd
from pyecharts import options as opts
from pyecharts.charts import Kline

def main():
    df = pd.read_csv('~/hazq/volumetest/512100.SH_day.csv', index_col=0, parse_dates=True)
    df['open'] = df['open'].astype(float)
    df['high'] = df['high'].astype(float)
    df['low'] = df['low'].astype(float)
    df['close'] = df['close'].astype(float)
    df['volume'] = df['volume'].astype(float)
    data =[ 
        list(df.open.values),
        list(df.high.values),
        list(df.low.values),
        list(df.close.values)]
    
    kline = Kline()
    print(df.index)
    timestamp = [datetime.datetime.strptime(str(pd.to_datetime(x)), '%Y-%m-%d %H:%M:%S').strftime('%Y/%m/%d') for x in df.index.values]
    print(timestamp)
    kline.add_xaxis(timestamp)
    kline.add_yaxis('kline', data)

    """
    kline.set_global_opts(
    title_opts=opts.TitleOpts(title="K线图示例"),
    xaxis_opts=opts.AxisOpts(is_scale=True),
    yaxis_opts=opts.AxisOpts(
        is_scale=True,
        splitline_opts=opts.SplitLineOpts(is_show=True),
        ),
    )
    """
    kline.render('1.html')
    print(data)
    print(df)

if __name__ == '__main__':
    main()
