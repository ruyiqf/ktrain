#coding:utf-8
import os
import sys

class Portfolio(object):
    """多品种组合类"""
    def __init__(self, init_capital):
        #初始资金
        self.ic = init_capital
        #仓位表{标的:PosStruct结构}
        self.stk2pos = dict()
        #现金
        self.cash = init_capital
        #净值表
        self.netvalue = list()
        self.datelist = list()
        #预买入标的
        self.pre4buy = dict()
        #预卖出标的
        self.pre4sell = dict()
        #组合权益
        self.asset = init_capital 
        #组合券的权益(不包括现金部分)
        self.stkvalue = 0
        #当日交易日时间
        self.trade_date = None
        #分策略止损比例
        self.stop_ratio = 0.1

    def gen_buypos(self):
        """生成买单仓位"""
        stknum = len(self.pre4buy)
        trd_buy = dict()
        if self.cash > 0 and stknum > 0:
            #当剩余额度大于0的时候才能买入
            amt4single = self.cash // stknum
            for elt in self.pre4buy:
                (f, df) = self.pre4buy[elt]
                posdata = PosStruct(amt4single * f)
                posdata.stop_ratio = self.stop_ratio
                posdata.buy_stk(df.iloc[-1])
                self.stk2pos[elt] = posdata
                self.cash -= amt4single * f
                self.stkvalue += df.iloc[-1].close * posdata.pos
                trd_buy[elt] = amt4single * f
            #更新组合总权益
            self.asset = self.cash + self.stkvalue
        else:
            print('Error, lack of cash:%f' % self.cash)
        print('####BUY####')
        print(list(self.stk2pos.keys()))
        return trd_buy
        
    def gen_sellpos(self):
        """生成卖单仓位"""
        trd_sell = dict()
        for elt in self.pre4sell:
            df = self.pre4sell[elt]
            posdata = self.stk2pos[elt]
            posdata.sell_stk(df.iloc[-1])
            self.cash += posdata.asset  
            self.stkvalue -= posdata.asset
            trd_sell[elt] = posdata.asset
        #更新组合总权益
        self.asset = self.cash + self.stkvalue
        #删除持仓表
        for elt in self.pre4sell:
            del self.stk2pos[elt]
        print('####SELL####')
        print(list(self.stk2pos.keys()))
        return trd_sell

    def add_stklist(self, stkid, fr, stkdata):
        """预买入仓位表
        :stkid: 买入标的
        :fr: 根据凯利公式的仓位比例
        :stkdata: 时间截面数据
        """
        if stkid not in self.stk2pos:
            self.pre4buy[stkid] = (fr, stkdata)
        else:
            print('Error not allowed repeat buy same stk %s' % stkid)

    def add_sell(self, stkid, stkdata):
        """预卖出标的
        :stkid: 卖出标的
        """
        if stkid in self.stk2pos:
            self.pre4sell[stkid] = stkdata

    def update_posvalue(self, stkid, stkdata):
        """计算特定持仓权益
        :stkid: 标的名称
        :stkdata: 时间截面数据
        """
        posdata = self.stk2pos[stkid] 
        #单一持仓标的需要计算损益
        posdata.cal_pnl(stkdata.iloc[-1])
        #检查是否触发止损
        if posdata.bsflag == '':
            self.cash += posdata.asset
            self.stkvalue -= posdata.asset
            del self.stk2pos[stkid]

    def update_portfolio(self):
        """更新组合的权益"""
        value = 0
        for elt in self.stk2pos:
            value += self.stk2pos[elt].asset
        self.stkvalue = value
        #更新总权益
        self.asset = self.stkvalue + self.cash

    def clean_prebuysell(self):
        """清理当日预买入卖出表"""
        self.pre4sell.clear()
        self.pre4buy.clear()

    def cal_netv(self, date, ps4h, ptype='hedge'):
        """计算净值
        :date: 日期
        :ps4h: 对冲头寸
        """
        if ptype == 'hedge':
            total_asset = self.asset + ps4h.asset
            total_ic = self.ic + ps4h.ic
        else:
            total_asset = self.asset
            total_ic = self.ic
        self.netvalue.append(round(total_asset / total_ic, 2))
        self.datelist.append(date)

    def cal_maxdd(self):
        """计算最大回撤"""
        pnl_max = pnl_min = self.netvalue[0]
        retrace = 0
        for elt in self.netvalue:
            if elt > pnl_max:
                pnl_max = elt
                pnl_min = elt
            elif elt < pnl_min:
                pnl_min = elt
                if (pnl_max - pnl_min) > retrace:
                    retrace = pnl_max - pnl_min
        return retrace

class DeliveryData(object):
    """交割数据类"""
    def __init__(self):
        #交易时间
        self.trade_time = ''
        #买入价格
        self.buy_price = 0
        #卖出价格
        self.sell_price = 0
        #交易量
        self.volume = 0
        #盈亏标记
        self.wl_flag = True
        #单笔盈亏
        self.pnl = 0

class PosStruct(object):
    """持仓结构"""
    def __init__(self, init_capital):
        self.ic = init_capital
        self.pos = 0
        self.stk = ''
        self.pnl = 0
        self.cash = init_capital
        #空仓
        self.bsflag = ''
        self.asset = init_capital
        self.buyprice = 0
        self.max_asset = 0
        self.stop_ratio = 0.01
        self.win_ratio = 0.07
        #净值表
        self.netvalue = list()
        self.datelist = list()
        #交割单
        self.delivery_sheet = list()
        #交易时间
        self.trade_time = ''
        #触发止损标记
        self.trigger_slflag = False

    def buy_stk(self, data):
        """买入现货
        :data: 日线数据
        """
        if self.bsflag == '':
            #空仓
            self.pos = self.cash // data.close 
            self.cash = self.cash - self.pos * data.close  
            self.asset = self.cash + self.pos * data.close
            self.buyprice = data.close
            self.bsflag = 'B'
            self.trade_time = data.ts
            if self.asset > self.max_asset:
                self.max_asset = self.asset
            print('Buy stk,pos:%f,asset:%f,bp:%f,bsflag:%s,ts:%s' % (self.pos, self.asset,
                self.buyprice, self.bsflag, data.ts))

    def sell_stk(self, data):
        """卖出现货
        :data: 日线数据
        """
        if self.pos > 0 and self.bsflag == 'B':
            #生成单笔交易单
            dd = DeliveryData()
            dd.trade_time = data.ts
            dd.buy_price = self.buyprice
            dd.sell_price = data.close
            dd.volume = self.pos
            dd.pnl = (data.close - self.buyprice) * self.pos
            dd.wl_flag = True if dd.pnl > 0 else False
            self.delivery_sheet.append(dd)

            self.cash += self.pos * data.close
            self.asset = self.cash
            self.bsflag = ''
            self.pos = 0
            self.pnl = 0
            self.buyprice = 0
            self.max_asset = 0
            self.trade_time = data.ts
            print('Sell stk,pos:%f,asset:%f,bp:%f,bsflag:%s,ts:%s' % (self.pos, self.asset,
                self.buyprice, self.bsflag, data.ts))

    def cal_pnl(self, data):
        """计算持仓损益
        """
        if self.pos > 0:
            self.pnl = (data.close - self.buyprice) * self.pos
            self.asset = self.pos * data.close + self.cash
            if self.asset > self.max_asset:
                self.max_asset = self.asset
            if self.asset < self.max_asset * (1 - self.stop_ratio):
                #止损
                self.sell_stk(data)
                self.trigger_slflag = True
        
    def cal_netv(self, date):
        """计算净值
        :date: 日期
        """
        self.netvalue.append(round(self.asset / self.ic, 2))
        self.datelist.append(date)

    def cal_maxdd(self):
        """计算最大回撤"""
        pnl_max = pnl_min = self.netvalue[0]
        retrace = 0
        for elt in self.netvalue:
            if elt > pnl_max:
                pnl_max = elt
                pnl_min = elt
            elif elt < pnl_min:
                pnl_min = elt
                if (pnl_max - pnl_min) > retrace:
                    retrace = pnl_max - pnl_min
        return retrace

    def cal_kelly(self):
        """根据交割单计算Kelly仓位"""
        win_cnt = 0
        loss_cnt = 0
        win_amt = 0
        loss_amt = 0
        for elt in self.delivery_sheet:
            if elt.wl_flag == True:
                win_cnt += 1
                win_amt += elt.pnl
            else:
                loss_cnt += 1
                loss_amt += abs(elt.pnl)
        if ((win_cnt > 0) and 
            (loss_cnt > 0)):
            #盈亏次数同时大于0计算仓位
            if (loss_amt / loss_cnt) > 0:
                b = (win_amt / win_cnt) / (loss_amt / loss_cnt)
                if b > 0:
                    p = win_cnt / (win_cnt + loss_cnt)
                    q = 1 - p
                    f = round((b * p - q) / b, 2)
                    print('#######Kelly statistic#######')
                    print('b:%f,p:%f,q:%f,f:%f' % (b, p, q, f))
                    return (b, f)
                else:
                    print('b is zero')
                    return (None, None)
            else:
                return (None, None)
        else:
            print('No trading')
            return (None, None)
        
