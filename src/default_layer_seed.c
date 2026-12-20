/*
 * 接続先ごとのベース層の初期割り当て (zmk-feature-default-layer 用)
 *
 * default-layer モジュールは全接続先が「未設定」(= 層0) の状態で始まり、
 * コンパイル時に既定値を与える手段が無い。そこで設定の読み込み完了時に、
 * まだ未設定の項目だけ moNa2 用の割り当てを書き込む。
 * Web UI で変更した項目は未設定ではなくなるので上書きしない。
 * settings_reset 後は再びこの割り当てに戻る。
 */

#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>
#include <zephyr/sys/util.h>

#include <cormoran/default-layer/default_layer.h>
#include <cormoran/zmk/custom_settings.h>
#include <zmk/endpoints.h>
#include <zmk/event_manager.h>

LOG_MODULE_DECLARE(zmk, CONFIG_ZMK_LOG_LEVEL);

/* config/mona2.keymap の層番号 */
#define LAYER_MAC 0
#define LAYER_WIN 1

/* BT プロファイル 0..4 の割り当て
 * BT0=MacBook, BT1=私用PC, BT2=社用PC, BT3=(未定・Win), BT4=iPhone */
static const int32_t ble_profile_layer[] = {
    LAYER_MAC, LAYER_WIN, LAYER_WIN, LAYER_WIN, LAYER_MAC,
};

/* USB は OS 判定で選ぶ。enum zmk_os: 0=unknown 1=windows 2=macos 3=linux 4=ios 5=android
 * unknown は未設定のまま (= 層0 の MAC) */
static const int32_t os_layer[ZMK_DEFAULT_LAYER_OS_COUNT] = {
    ZMK_DEFAULT_LAYER_UNSET, LAYER_WIN, LAYER_MAC, LAYER_WIN, LAYER_MAC, LAYER_WIN,
};

static void seed_endpoint(struct zmk_endpoint_instance ep, int32_t value) {
    int idx = zmk_endpoint_instance_to_index(ep);
    if (idx < 0 || idx >= ZMK_ENDPOINT_COUNT) {
        return;
    }
    if (zmk_default_layer_get_endpoint(idx) != ZMK_DEFAULT_LAYER_UNSET) {
        return;
    }
    int rc = zmk_default_layer_set_endpoint(idx, value, "mona2-seed");
    if (rc != 0) {
        LOG_WRN("mona2 default-layer seed failed endpoint=%d rc=%d", idx, rc);
    }
}

static int seed_listener(const zmk_event_t *eh) {
    if (!as_zmk_custom_settings_initialized(eh)) {
        return ZMK_EV_EVENT_BUBBLE;
    }

    for (int os = 0; os < ZMK_DEFAULT_LAYER_OS_COUNT; os++) {
        if (os_layer[os] != ZMK_DEFAULT_LAYER_UNSET &&
            zmk_default_layer_get_os(os) == ZMK_DEFAULT_LAYER_UNSET) {
            zmk_default_layer_set_os(os, os_layer[os], "mona2-seed");
        }
    }

#if IS_ENABLED(CONFIG_ZMK_USB)
    seed_endpoint((struct zmk_endpoint_instance){.transport = ZMK_TRANSPORT_USB},
                  ZMK_DEFAULT_LAYER_OS_DETECTION);
#endif

#if IS_ENABLED(CONFIG_ZMK_BLE)
    for (int i = 0; i < (int)ARRAY_SIZE(ble_profile_layer) && i < ZMK_ENDPOINT_BLE_COUNT; i++) {
        seed_endpoint((struct zmk_endpoint_instance){.transport = ZMK_TRANSPORT_BLE,
                                                     .ble = {.profile_index = i}},
                      ble_profile_layer[i]);
    }
#endif

    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(mona2_default_layer_seed, seed_listener);
ZMK_SUBSCRIPTION(mona2_default_layer_seed, zmk_custom_settings_initialized);
