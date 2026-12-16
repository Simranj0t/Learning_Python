
# Day 96   -----  # AsyncIO

"""import time

def function1():
    time.sleep(1)
    print("funct 1")

def function2():
    time.sleep(1)
    print("funct 2")

def function3():
    time.sleep(1)
    print("funct 3")

function1()
function2()
function3()"""

"""import time
import asyncio
async def function1():
    time.sleep(1)
    print("funct 1")

async def function2():
    time.sleep(1)
    print("funct 2")

async def function3():
    time.sleep(1)
    print("funct 3")

async def main():
    await function1()
    await function2()
    await function3()
asyncio.run(main())
"""
### Still the code runs in the same time frame i.e. 9 sec for the solution we use the code 
"""
import asyncio

async def function1():
    await asyncio.sleep(3)
    print("function1")

async def function2():
    await asyncio.sleep(3)
    print("function2")

async def function3():
    await asyncio.sleep(3)
    print("function3")

async def main():
    await asyncio.gather(
        function1(),
        function2(),
        function3()
    )

asyncio.run(main())

"""
"""
import time
import asyncio

async def function1():
    time.sleep(3)
    print("funct1")

async def function2():
    time.sleep(3)
    print("funct2")

async def function3():
    time.sleep(3)
    print("funct3")

async def main():
    await function1()
    await function2()
    await function3()

asyncio.run(main())
"""

import asyncio

async def function1():
    await asyncio.sleep(3)
    print("funct1")

async def function2():
    await asyncio.sleep(3)
    print("funct2")

async def function3():
    await asyncio.sleep(3)
    print("funct3")

async def main():
    await asyncio.gather(
        function1(),
        function2(),
        function3()
    )

asyncio.run(main())