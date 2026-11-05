#ifndef STM32U5G9J_DK2_H_
#define STM32U5G9J_DK2_H_

// STM32U5G9J-DK2: 5" 800x480 RGB parallel LCD (RK050HR18) driven directly by
// LTDC (no DSI), GT911 capacitive touch on I2C2.

// The MCU runs from 3.3 V (BOR level 4, ~2.8 V)
#define VDD_3V3 1

// The UI is enlarged by DISPLAY_UPSCALE_NUM / DISPLAY_UPSCALE_DEN on the panel
// (nearest neighbour); used by both the display panel and the touch driver.
#define DISPLAY_UPSCALE_NUM 5
#define DISPLAY_UPSCALE_DEN 4

// LCD_ON (display enable)
#define DISPLAY_ENABLE_PIN GPIO_PIN_4
#define DISPLAY_ENABLE_PORT GPIOE
#define DISPLAY_ENABLE_CLK_ENA __HAL_RCC_GPIOE_CLK_ENABLE

#define BACKLIGHT_PIN_PIN GPIO_PIN_6
#define BACKLIGHT_PIN_PORT GPIOE
#define BACKLIGHT_PIN_CLK_ENABLE() __HAL_RCC_GPIOE_CLK_ENABLE()

#define I2C_COUNT 2
#define I2C_INSTANCE_0 I2C2
#define I2C_INSTANCE_0_CLK_EN __HAL_RCC_I2C2_CLK_ENABLE
#define I2C_INSTANCE_0_CLK_DIS __HAL_RCC_I2C2_CLK_DISABLE
#define I2C_INSTANCE_0_PIN_AF GPIO_AF4_I2C2
#define I2C_INSTANCE_0_SDA_PORT GPIOF
#define I2C_INSTANCE_0_SDA_PIN GPIO_PIN_0
#define I2C_INSTANCE_0_SDA_CLK_EN __HAL_RCC_GPIOF_CLK_ENABLE
#define I2C_INSTANCE_0_SCL_PORT GPIOF
#define I2C_INSTANCE_0_SCL_PIN GPIO_PIN_1
#define I2C_INSTANCE_0_SCL_CLK_EN __HAL_RCC_GPIOF_CLK_ENABLE
#define I2C_INSTANCE_0_RESET_REG &RCC->APB1RSTR1
#define I2C_INSTANCE_0_RESET_BIT RCC_APB1RSTR1_I2C2RST
#define I2C_INSTANCE_0_EV_IRQHandler I2C2_EV_IRQHandler
#define I2C_INSTANCE_0_ER_IRQHandler I2C2_ER_IRQHandler
#define I2C_INSTANCE_0_EV_IRQn I2C2_EV_IRQn
#define I2C_INSTANCE_0_ER_IRQn I2C2_ER_IRQn
#define I2C_INSTANCE_0_GUARD_TIME 0

// OPTIGA Trust M shield on the Arduino headers (hw/optiga-shield):
// SDA = D14 = PG13, SCL = D15 = PG14, 1k5 pull-ups on the shield
#define I2C_INSTANCE_1 I2C1
#define I2C_INSTANCE_1_CLK_EN __HAL_RCC_I2C1_CLK_ENABLE
#define I2C_INSTANCE_1_CLK_DIS __HAL_RCC_I2C1_CLK_DISABLE
#define I2C_INSTANCE_1_PIN_AF GPIO_AF4_I2C1
#define I2C_INSTANCE_1_SDA_PORT GPIOG
#define I2C_INSTANCE_1_SDA_PIN GPIO_PIN_13
#define I2C_INSTANCE_1_SDA_CLK_EN __HAL_RCC_GPIOG_CLK_ENABLE
#define I2C_INSTANCE_1_SCL_PORT GPIOG
#define I2C_INSTANCE_1_SCL_PIN GPIO_PIN_14
#define I2C_INSTANCE_1_SCL_CLK_EN __HAL_RCC_GPIOG_CLK_ENABLE
#define I2C_INSTANCE_1_RESET_REG &RCC->APB1RSTR1
#define I2C_INSTANCE_1_RESET_BIT RCC_APB1RSTR1_I2C1RST
#define I2C_INSTANCE_1_EV_IRQHandler I2C1_EV_IRQHandler
#define I2C_INSTANCE_1_ER_IRQHandler I2C1_ER_IRQHandler
#define I2C_INSTANCE_1_EV_IRQn I2C1_EV_IRQn
#define I2C_INSTANCE_1_ER_IRQn I2C1_ER_IRQn
#define I2C_INSTANCE_1_GUARD_TIME 50  // Optiga requires 50us guard time
#define I2C_INSTANCE_1_GTZC_PERIPH GTZC_PERIPH_I2C1

#define TOUCH_I2C_INSTANCE 0

// Blue USER button B2 (PC13, high when pressed): held at power-on, the
// bootloader stays instead of starting the firmware. Touch-at-boot is not
// reliable on the GT911, which recalibrates a finger present at power-up away.
#define BOOTLOADER_BUTTON_PORT GPIOC
#define BOOTLOADER_BUTTON_PIN GPIO_PIN_13
#define BOOTLOADER_BUTTON_CLK_ENA __HAL_RCC_GPIOC_CLK_ENABLE
#define BOOTLOADER_BUTTON_PRESSED GPIO_PIN_SET

// OPTIGA reset = D2 = PB11 (5k6 pull-down on the shield). VCC is the board's
// 3V3, so there is no power switch (OPTIGA_PWR_* left undefined).
#define OPTIGA_I2C_INSTANCE 1
#define OPTIGA_RST_PORT GPIOB
#define OPTIGA_RST_PIN GPIO_PIN_11
#define OPTIGA_RST_CLK_EN __HAL_RCC_GPIOB_CLK_ENABLE

// The shield currently carries an OPTIGA Trust M *Express* (SLS32AIA010MK...
// XTMA3): 0xE140 (pairing secret) and 0xF1D0 are locked at the factory to
// chip-unique secrets we don't have. So: no shielded connection (plain I2C),
// and the PIN secret lives in the free 0xF1DB instead of 0xF1D0. Remove this
// once the shield has a standard Trust M V3 (MK...XTMB2), then optiga-pair.
#define OPTIGA_EXPRESS_UNPAIRED 1

// GT911 control lines (RST is shared with the red user LED LD2)
#define TOUCH_RST_PORT GPIOD
#define TOUCH_RST_PIN GPIO_PIN_2
#define TOUCH_RST_CLK_ENA __HAL_RCC_GPIOD_CLK_ENABLE
#define TOUCH_INT_PORT GPIOE
#define TOUCH_INT_PIN GPIO_PIN_5
#define TOUCH_INT_CLK_ENA __HAL_RCC_GPIOE_CLK_ENABLE

#endif  // STM32U5G9J_DK2_H_
