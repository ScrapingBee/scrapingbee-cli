"""Walmart search and product commands."""

from __future__ import annotations

import asyncio

import click
from click_option_group import optgroup

from ..batch import (
    _find_completed_n,
    get_batch_usage,
    read_input_file,
    resolve_batch_concurrency,
    run_api_batch,
    validate_batch_run,
)
from ..cli_utils import (
    BOOL_STR,
    DEVICE_DESKTOP_MOBILE_TABLET,
    NormalizedChoice,
    _batch_options,
    _validate_page,
    _validate_price_range,
    check_api_response,
    norm_val,
    parse_bool,
    prepare_batch_inputs,
    store_common_options,
    write_output,
)
from ..client import Client
from ..config import BASE_URL, get_api_key

WALMART_SORT_BY = ["best-match", "price-low", "price-high", "best-seller"]


@click.command("walmart-search")
@click.argument("query", required=False)
@optgroup.group("Pagination & filters", help="Pages, price, and sort")
@optgroup.option("--start-page", type=int, default=None, help="Starting page number.")
@optgroup.option("--min-price", type=int, default=None, help="Minimum price filter (integer).")
@optgroup.option("--max-price", type=int, default=None, help="Maximum price filter (integer).")
@optgroup.option(
    "--sort-by",
    type=NormalizedChoice(WALMART_SORT_BY, case_sensitive=False),
    default=None,
    help="Sort order.",
)
@optgroup.group("Device & delivery", help="Device, domain, fulfillment")
@optgroup.option(
    "--device",
    type=click.Choice(DEVICE_DESKTOP_MOBILE_TABLET, case_sensitive=False),
    default=None,
    help="Device: desktop, mobile, or tablet.",
)
@optgroup.option("--domain", type=str, default=None, help="Walmart domain.")
@optgroup.option(
    "--fulfillment-speed",
    type=str,
    default=None,
    help="Fulfillment: today, tomorrow, 2-days, anytime.",
)
@optgroup.option(
    "--fulfillment-type",
    type=str,
    default=None,
    help="Fulfillment type: in_store (needs --store-id) or delivery (needs --delivery-zip).",
)
@optgroup.option("--delivery-zip", type=str, default=None, help="Delivery ZIP code.")
@optgroup.option("--store-id", type=str, default=None, help="Walmart store ID.")
@optgroup.group("Output", help="Response format")
@optgroup.option("--add-html", type=BOOL_STR, default=None, help="Include full HTML (true/false).")
@optgroup.option("--light-request", type=BOOL_STR, default=None, help="Light request (true/false).")
@optgroup.option("--screenshot", type=BOOL_STR, default=None, help="Take screenshot (true/false).")
@optgroup.option(
    "--tag",
    type=str,
    default=None,
    help="Optional label included in API response headers.",
)
@_batch_options
@click.pass_obj
def walmart_search_cmd(
    obj: dict,
    query: str | None,
    start_page: int | None,
    min_price: int | None,
    max_price: int | None,
    sort_by: str | None,
    device: str | None,
    domain: str | None,
    fulfillment_speed: str | None,
    fulfillment_type: str | None,
    delivery_zip: str | None,
    store_id: str | None,
    add_html: str | None,
    light_request: str | None,
    screenshot: str | None,
    tag: str | None,
    **kwargs,
) -> None:
    """Search Walmart products."""
    store_common_options(obj, **kwargs)
    input_file = obj.get("input_file")
    if not input_file and not query:
        click.echo("expected one search query, or use --input-file for batch", err=True)
        raise SystemExit(1)
    try:
        key = get_api_key(None)
    except ValueError as e:
        click.echo(str(e), err=True)
        raise SystemExit(1)
    _validate_page(start_page, "start_page")
    _validate_price_range(min_price, max_price)

    if input_file:
        if query:
            click.echo("cannot use both --input-file and positional query", err=True)
            raise SystemExit(1)
        try:
            inputs = read_input_file(input_file, input_column=obj.get("input_column"))
        except ValueError as e:
            click.echo(str(e), err=True)
            raise SystemExit(1)
        inputs = prepare_batch_inputs(inputs, obj)
        usage_info = get_batch_usage(None)
        try:
            validate_batch_run(obj["concurrency"], len(inputs), usage_info)
        except ValueError as e:
            click.echo(str(e), err=True)
            raise SystemExit(1)
        concurrency = resolve_batch_concurrency(obj["concurrency"], usage_info, len(inputs))

        skip_n = (
            _find_completed_n(obj.get("output_dir") or "") if obj.get("resume") else frozenset()
        )

        async def api_call(client, q):
            return await client.walmart_search(
                q,
                start_page=start_page,
                min_price=min_price,
                max_price=max_price,
                sort_by=norm_val(sort_by),
                device=device,
                domain=domain,
                fulfillment_speed=norm_val(fulfillment_speed),
                fulfillment_type=norm_val(fulfillment_type),
                delivery_zip=delivery_zip,
                store_id=store_id,
                add_html=parse_bool(add_html),
                light_request=parse_bool(light_request),
                screenshot=parse_bool(screenshot),
                tag=tag,
                retries=int(obj.get("retries") or 3),
                backoff=float(obj.get("backoff") or 2.0),
            )

        run_api_batch(
            key=key,
            inputs=inputs,
            concurrency=concurrency,
            from_user=obj["concurrency"] > 0,
            skip_n=skip_n,
            output_dir=obj.get("output_dir") or None,
            verbose=obj["verbose"],
            show_progress=obj.get("progress", True),
            api_call=api_call,
            on_complete=obj.get("on_complete"),
            output_format=obj.get("output_format"),
            post_process=obj.get("post_process"),
            update_csv_path=input_file if obj.get("update_csv") else None,
            input_column=obj.get("input_column"),
            output_file=obj.get("output_file") or None,
            extract_field=obj.get("extract_field"),
            fields=obj.get("fields"),
        )
        return

    if not query:
        click.echo("expected one search query, or use --input-file for batch", err=True)
        raise SystemExit(1)

    async def _single() -> None:
        async with Client(key, BASE_URL) as client:
            data, headers, status_code = await client.walmart_search(
                query,
                start_page=start_page,
                min_price=min_price,
                max_price=max_price,
                sort_by=norm_val(sort_by),
                device=device,
                domain=domain,
                fulfillment_speed=norm_val(fulfillment_speed),
                fulfillment_type=norm_val(fulfillment_type),
                delivery_zip=delivery_zip,
                store_id=store_id,
                add_html=parse_bool(add_html),
                light_request=parse_bool(light_request),
                screenshot=parse_bool(screenshot),
                tag=tag,
                retries=int(obj.get("retries") or 3),
                backoff=float(obj.get("backoff") or 2.0),
            )
        check_api_response(data, status_code)
        from ..credits import walmart_credits

        write_output(
            data,
            headers,
            status_code,
            obj["output_file"],
            obj["verbose"],
            smart_extract=obj.get("smart_extract"),
            extract_field=obj.get("extract_field"),
            fields=obj.get("fields"),
            command="walmart-search",
            credit_cost=walmart_credits(parse_bool(light_request)),
        )

    asyncio.run(_single())


@click.command("walmart-product")
@click.argument("product_id", required=False)
@optgroup.group("Device & locale", help="Device, domain, and delivery location")
@optgroup.option(
    "--device",
    type=click.Choice(DEVICE_DESKTOP_MOBILE_TABLET, case_sensitive=False),
    default=None,
    help="Device: desktop, mobile, or tablet.",
)
@optgroup.option("--domain", type=str, default=None, help="Walmart domain.")
@optgroup.option("--delivery-zip", type=str, default=None, help="Delivery ZIP code.")
@optgroup.option("--store-id", type=str, default=None, help="Walmart store ID.")
@optgroup.group("Output", help="Response format options")
@optgroup.option("--add-html", type=BOOL_STR, default=None, help="Include full HTML (true/false).")
@optgroup.option("--light-request", type=BOOL_STR, default=None, help="Light request (true/false).")
@optgroup.option("--screenshot", type=BOOL_STR, default=None, help="Take screenshot (true/false).")
@optgroup.option(
    "--tag",
    type=str,
    default=None,
    help="Optional label included in API response headers.",
)
@_batch_options
@click.pass_obj
def walmart_product_cmd(
    obj: dict,
    product_id: str | None,
    device: str | None,
    domain: str | None,
    delivery_zip: str | None,
    store_id: str | None,
    add_html: str | None,
    light_request: str | None,
    screenshot: str | None,
    tag: str | None,
    **kwargs,
) -> None:
    """Fetch Walmart product details by product ID."""
    store_common_options(obj, **kwargs)
    input_file = obj.get("input_file")
    if not input_file and not product_id:
        click.echo("expected one product ID, or use --input-file for batch", err=True)
        raise SystemExit(1)
    try:
        key = get_api_key(None)
    except ValueError as e:
        click.echo(str(e), err=True)
        raise SystemExit(1)

    if input_file:
        if product_id:
            click.echo("cannot use both --input-file and positional product-id", err=True)
            raise SystemExit(1)
        try:
            inputs = read_input_file(input_file, input_column=obj.get("input_column"))
        except ValueError as e:
            click.echo(str(e), err=True)
            raise SystemExit(1)
        inputs = prepare_batch_inputs(inputs, obj)
        usage_info = get_batch_usage(None)
        try:
            validate_batch_run(obj["concurrency"], len(inputs), usage_info)
        except ValueError as e:
            click.echo(str(e), err=True)
            raise SystemExit(1)
        concurrency = resolve_batch_concurrency(obj["concurrency"], usage_info, len(inputs))

        skip_n = (
            _find_completed_n(obj.get("output_dir") or "") if obj.get("resume") else frozenset()
        )

        async def api_call(client, pid):
            return await client.walmart_product(
                pid,
                device=device,
                domain=domain,
                delivery_zip=delivery_zip,
                store_id=store_id,
                add_html=parse_bool(add_html),
                light_request=parse_bool(light_request),
                screenshot=parse_bool(screenshot),
                tag=tag,
                retries=int(obj.get("retries") or 3),
                backoff=float(obj.get("backoff") or 2.0),
            )

        run_api_batch(
            key=key,
            inputs=inputs,
            concurrency=concurrency,
            from_user=obj["concurrency"] > 0,
            skip_n=skip_n,
            output_dir=obj.get("output_dir") or None,
            verbose=obj["verbose"],
            show_progress=obj.get("progress", True),
            api_call=api_call,
            on_complete=obj.get("on_complete"),
            output_format=obj.get("output_format"),
            post_process=obj.get("post_process"),
            update_csv_path=input_file if obj.get("update_csv") else None,
            input_column=obj.get("input_column"),
            output_file=obj.get("output_file") or None,
            extract_field=obj.get("extract_field"),
            fields=obj.get("fields"),
        )
        return

    if not product_id:
        click.echo("expected one product ID, or use --input-file for batch", err=True)
        raise SystemExit(1)

    async def _single() -> None:
        async with Client(key, BASE_URL) as client:
            data, headers, status_code = await client.walmart_product(
                product_id,
                device=device,
                domain=domain,
                delivery_zip=delivery_zip,
                store_id=store_id,
                add_html=parse_bool(add_html),
                light_request=parse_bool(light_request),
                screenshot=parse_bool(screenshot),
                tag=tag,
                retries=int(obj.get("retries") or 3),
                backoff=float(obj.get("backoff") or 2.0),
            )
        check_api_response(data, status_code)
        from ..credits import walmart_credits

        write_output(
            data,
            headers,
            status_code,
            obj["output_file"],
            obj["verbose"],
            smart_extract=obj.get("smart_extract"),
            extract_field=obj.get("extract_field"),
            fields=obj.get("fields"),
            command="walmart-product",
            credit_cost=walmart_credits(parse_bool(light_request)),
        )

    asyncio.run(_single())


def register(cli: click.Group) -> None:
    cli.add_command(walmart_search_cmd, "walmart-search")
    cli.add_command(walmart_product_cmd, "walmart-product")
