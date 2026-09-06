import hashlib
import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import uart, sensor, binary_sensor
from esphome.const import CONF_ID

DEPENDENCIES = ["uart"]

alzaergo_et1_desk_ns = cg.esphome_ns.namespace("alzaergo_et1_desk")
AlzaErgoET1Desk = alzaergo_et1_desk_ns.class_(
    "AlzaErgoET1Desk", cg.Component, uart.UARTDevice
)

CONF_HEIGHT = "height"
CONF_LOCK = "lock"

CONFIG_SCHEMA = (
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(AlzaErgoET1Desk),
            cv.Required(CONF_HEIGHT): sensor.sensor_schema(),
            cv.Required(CONF_LOCK): binary_sensor.binary_sensor_schema(),
        }
    )
    .extend(cv.COMPONENT_SCHEMA)
    .extend(uart.UART_DEVICE_SCHEMA)
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)

    height_conf = config.get(CONF_HEIGHT)
    sens = await sensor.new_sensor(height_conf)
    cg.add(var.set_height(sens))

    # copied from https://github.com/esphome/esphome/blob/dev/esphome/components/globals/__init__.py#L63
    value = height_conf[CONF_ID].id
    if isinstance(value, str):
        value = value.encode()
    hash_ = int(hashlib.md5(value).hexdigest()[:8], 16)
    cg.add(var.set_name_hash(hash_))

    lock_conf = config.get(CONF_LOCK)
    lock = await binary_sensor.new_binary_sensor(lock_conf)
    cg.add(var.set_lock(lock))
