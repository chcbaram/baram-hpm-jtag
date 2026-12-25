from sch import *
pg=Page('CONNECTOR','67e7bd42302adb37')
pg.keep('CONNECTOR',lambda x,y: True)
# CN3 2번 SWDIO: 원본은 JTAG_TDO, HPM 은 JTAG_TMS
i=pg.p.index(('JTAG_TDO',1230,580,'L')); pg.p[i]=('JTAG_TMS',1230,580,'L')
pg.text(1225,580,'SWDIO = TMS'); pg.text(1225,570,'SWCLK = TCK')
