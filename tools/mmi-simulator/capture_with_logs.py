import asyncio
from playwright.async_api import async_playwright
S='/tmp/claude-0/s/447972259876/scratchpad/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1876,'height':720})
        logs=[]
        pg.on('console', lambda m: logs.append(m.type+': '+m.text[:300]))
        await pg.goto('http://localhost:8766/#/main', wait_until='load')
        await pg.wait_for_timeout(50000)
        await pg.mouse.click(65,262); await pg.wait_for_timeout(12000)
        await pg.screenshot(path=S+'r_radio.png')
        print(pg.url.split('#')[-1], flush=True)
        open(S+'radio_logs.txt','w').write('\n'.join(logs))
        await b.close()
asyncio.run(main())
