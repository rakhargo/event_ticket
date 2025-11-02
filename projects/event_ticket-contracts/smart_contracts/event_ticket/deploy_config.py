import logging
import algokit_utils

logger = logging.getLogger(__name__)

def deploy() -> None:
    from smart_contracts.artifacts.event_ticket.event_ticket_client import (
        EventTicketFactory,
        InitializeEventAsaArgs,
    )

    # 1️⃣ Load Algorand environment
    algorand = algokit_utils.AlgorandClient.from_environment()
    deployer_ = algorand.account.from_environment("DEPLOYER")

    # 2️⃣ Get app factory
    factory = algorand.client.get_typed_app_factory(
        EventTicketFactory, default_sender=deployer_.address
    )

    # 3️⃣ Deploy or update the app
    app_client, result = factory.deploy(
        on_update=algokit_utils.OnUpdate.AppendApp,
        on_schema_break=algokit_utils.OnSchemaBreak.AppendApp,
    )
    # pass

    # # 4️⃣ Fund the app with 1 Algo (for inner tx fees)
    # if result.operation_performed in [
    #     algokit_utils.OperationPerformed.Create,
    #     algokit_utils.OperationPerformed.Replace,
    # ]:
    #     algorand.send.payment(
    #         algokit_utils.PaymentParams(
    #             amount=algokit_utils.AlgoAmount(algo=1),
    #             sender=deployer_.address,
    #             receiver=app_client.app_address,
    #         )
    #     )

    # # 5️⃣ Create a sample event (call create_event)
    # args = CreateEventArgs(name="Concert", price=1_000_000, supply=5)
    # response = app_client.send.create_event(args=args)
    # logger.info(
    #     f"✅ Deployed {app_client.app_name} (App ID: {app_client.app_id}) "
    #     f"and created event '{args.name}' with price={args.price} μAlgo, supply={args.supply}"
    # )
