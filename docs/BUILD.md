# Проверка исходных патчей

Для разработчиков на Linux. Понадобятся Git, Python 3.9+ и место под шесть открытых деревьев. Скрипты не обращаются к колонке, не собирают и не загружают модули.

```sh
git clone https://github.com/ryysel/Station-WiFi-Drivers.git
cd Station-WiFi-Drivers
sha256sum -c SHA256SUMS
sh tools/fetch.sh
python3 tools/check.py work
```

`fetch.sh` получает коммиты из `refs.tsv` в `work/<семейство>`. `check.py` читает оригиналы через `git show`, применяет патчи к копиям во временной папке и проверяет уникальность отпечатков. Вывод `OK` подтверждает только применимость. Для ручной работы в чистой копии, например W1:

```sh
git -C work/w1 apply --check "$PWD/patches/w1.patch"
git -C work/w1 apply "$PWD/patches/w1.patch"
# Только для Стрит с Linux 5.15, после w1.patch:
git -C work/w1 apply --check "$PWD/patches/w1-mango-5.15.patch"
```

Для остальных семейств возьмите одноимённый основной патч. Скрипты не перезаписывают локальные изменения принудительно. Для чистого повторения используйте отдельное дерево.

## Условия сборки

Используйте штатное дерево ядра **конкретной** ревизии, его `.config`, заголовки BSP, подходящие `ARCH`/`CROSS_COMPILE`, таблицу экспортов и при `MODVERSIONS` заводской `Module.symvers`. Одного `modules_prepare` недостаточно. Общая форма внешней сборки: `make -C "$KERNEL" O="$KBUILD" M="$MODULE_DIR" modules`. Конкретные переменные смотрите в Makefile каждого проекта.

| Дерево | `MODULE_DIR` относительно дерева | Особенности исследованной конфигурации |
|---|---|---|
| `w1` | `project_w1/vmac` | `SYSTEM_TYPE=SYSTEM64` или `SYSTEM32` для Стрит; `experimental_sta_4addr` выключен по умолчанию. |
| `w2l` | `aml_drv` | `CONFIG_AML_FULLMAC=m SDIO_MODE_ON=y CONFIG_AML_PLATFORM_ANDROID=n`, вместе с `w2l_comm`. |
| `rtl` | `rtl88x2CS` | `USER_MODULE_NAME=88x2cs STATION_4ADDR=y CONFIG_RTW_ANDROID=0`. |
| `dhd` | корень дерева | `MODULE_NAME=dhd CONFIG_BCMDHD=m CONFIG_BCMDHD_SDIO=y CONFIG_BCMDHD_DWDS=y STATION_4ADDR=y`. Лабораторный вариант без `WL_CLIENT_SAE`. |
| `nxp` | `mxm_wifiex/wlan_src` | Пара `moal` + `mlan` для SD8997. `sta_foreign_tx` — счётчик, не подтверждение моста. |
| `unisoc` | `WIFI` | `UNISOC_BSP_INCLUDE` указывает на `BSP/include`, `TARGET_BUILD_VARIANT=user`. Экспериментальные флаги 4addr и очереди данных выключены по умолчанию. |

## Почему нет универсального `.ko`

В лаборатории на 5.4.180 W2L расходятся 10 из 43 сравнимых CRC символов. На W1 для 5.4.180, 5.4.283 и 5.15.137 расходятся 4 из 14. Для 4.9 сопоставлялись импорты, у разных версий есть дополнительные зависимости. Совпадающий `vermagic` этого не обнаруживает. Встроенные ICCM/DCCM у Стрит отличаются от ARM64 W1, у Realtek отличается длина массива NIC. Не переносите встроенные образы между ревизиями.

Для обсуждения совместимости приложите модель, версию ОС, JSON из Luna и сведения о доступных исходниках ядра. Не публикуйте заводские образы и чужие бинарные файлы.
