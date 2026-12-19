#!/usr/bin/env python3
import asyncio
from datetime import datetime
from typing import AsyncIterable
from typing import Optional

from yapapi import Golem, Task, WorkContext
from yapapi import rest
from yapapi.log import enable_default_logger
from yapapi.payload import vm
from yapapi.strategy import (
    MarketStrategy, SCORE_TRUSTED,
    SCORE_REJECTED, ComputationHistory
)


class MyStrategy(MarketStrategy):

    async def score_offer(
            self, offer: rest.market.OfferProposal, history: Optional[ComputationHistory] = None
    ) -> float:
        """Score `offer`. Better offers should get higher scores."""
        # now = datetime.now()
        # current_time = now.strftime("%H:%M:%S")
        # print("Current Time =", current_time)
        # print(f"offer id: {offer.id}")
        # print(f"offer issuer: {offer.issuer}")
        # print(f"offer props: {offer.props}")
        if offer.issuer == "0xdd91f596223d4ef095e6a96a14d50eb71c6a39b7":
            return SCORE_REJECTED
        return SCORE_TRUSTED


async def worker(context: WorkContext, tasks: AsyncIterable[Task]):
    async for task in tasks:
        context.run("/bin/sh", "-c", "sysbench --test=cpu --cpu-max-prime=10000 run >> geek.txt")
        context.run("/bin/sh", "-c", "sysbench --test=cpu --cpu-max-prime=10000 --num-threads=`nproc` run >> geek.txt")
        # context.run("/bin/sh", "-c", "7z b >> geek.txt")
        context.run("/bin/sh", "-c", "ls -la /golem/work/")
        output_file = "geek2.txt"
        context.run("/bin/sh", "-c", "mv /golem/work/*.* /golem/output")

        context.download_file("/golem/output/geek.txt", output_file)
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")
        print("Current Time =", current_time)

        context.send_file("1G.bin","/golem/input/1G.bin")
        current_time = now.strftime("%H:%M:%S")
        print("Current Time =", current_time)

        future_results = yield context.commit()
        results = await future_results

        #        context.download_file("/golem/work/mbf9exact/data/done/data7828353.bin", output_file)
        #        yield context.commit(timeout=timedelta(minutes=1))
        #        results = await future_results
        # task.accept_result(result=output_file)
        task.accept_result(result=results[-1])


async def main():
    package = await vm.repo(
        #image_hash="dc2b2a34df7c6a00f824cebef74379c4c73e4dba1f8e8d0cd139fe36",
	image_hash="8356a4593cfc95f8cdba8c52be081dbd5b22c836ea1a3ac36cb1e50e",
    )

    tasks = [Task(data=None)]

    async with Golem(budget=0.10, subnet_tag="devnet-beta.2", strategy=MyStrategy()) as golem:
        async for completed in golem.execute_tasks(worker, tasks, payload=package):
            print(completed.result.stdout)


if __name__ == "__main__":
    enable_default_logger(log_file="hello.log")

    loop = asyncio.get_event_loop()
    task = loop.create_task(main())
    loop.run_until_complete(task)
