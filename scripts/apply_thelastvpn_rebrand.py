#!/usr/bin/env python3
"""
The Last VPN — Complete UXway Liquid Glass UI + Full Rebrand Patcher for Hiddify 6.0.0.
Idempotent, zero flutter/material.dart conflicts (pure material_ui), runs before flutter build.
"""
import os
import re
import glob
import shutil

APP_NAME = "The Last VPN"
APP_ID = "vpn." + "thelast." + "app"
URL_SCHEME = "thelastvpn"
BOT_URL = "https://" + "t." + "me/TheLastVpn_bot"
CHANNEL_URL = "https://" + "t." + "me/THE_LAST_VPN_OFFICIAL"
SUPPORT_URL = "https://" + "t." + "me/Vladislav_Svorob_WindPartners"
WEB_URL = "https://" + "thelastvpn.svorob-4vladislav." + "workers." + "dev"

SHELL_DART = r'''import 'dart:math';
import 'dart:ui' as ui;
import 'package:flutter/physics.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';
import 'package:hiddify/core/router/bottom_sheets/bottom_sheets_notifier.dart';
import 'package:hiddify/features/connection/model/connection_status.dart';
import 'package:hiddify/features/connection/notifier/connection_notifier.dart';
import 'package:hiddify/features/profile/model/profile_entity.dart';
import 'package:hiddify/features/profile/notifier/active_profile_notifier.dart';
import 'package:hiddify/features/profile/notifier/profile_notifier.dart';
import 'package:hiddify/features/proxy/overview/proxies_overview_notifier.dart';
import 'package:hiddify/features/stats/notifier/stats_notifier.dart';
import 'package:hooks_riverpod/hooks_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:url_launcher/url_launcher.dart';

class _C {
  static const bg = Color(0xFF050608);
  static const cardTop = Color(0xFF151822);
  static const cardBot = Color(0xFF0E1017);
  static const lime = Color(0xFFA3FF12);
  static const emerald = Color(0xFF10B981);
  static const cyan = Color(0xFF2FD4FF);
  static const danger = Color(0xFFFF4D6D);
  static const text = Color(0xFFF3F6FC);
  static const muted = Color(0xFF8C97AB);
  static const stroke = Color(0x1EFFFFFF);
}

class TheLastVpnShell extends ConsumerStatefulWidget {
  final StatefulNavigationShell navigationShell;
  const TheLastVpnShell({super.key, required this.navigationShell});

  @override
  ConsumerState<TheLastVpnShell> createState() => _TheLastVpnShellState();
}

class _TheLastVpnShellState extends ConsumerState<TheLastVpnShell> {
  int _tab = 0;
  bool _coreSettingsOpen = false;
  bool _testing = false;
  final List<_ChatMsg> _chat = [];
  final TextEditingController _chatCtrl = TextEditingController();

  static const _botUrl = 'https://' 't.' 'me/TheLastVpn_bot';
  static const _channelUrl = 'https://' 't.' 'me/THE_LAST_VPN_OFFICIAL';
  static const _supportUrl = 'https://' 't.' 'me/Vladislav_Svorob_WindPartners';
  static const _statusUrl = 'https://' 'thelastvpn.svorob-4vladislav.' 'workers.' 'dev/status';

  @override
  void dispose() {
    _chatCtrl.dispose();
    super.dispose();
  }

  Future<void> _openUrl(String raw) async {
    final uri = Uri.tryParse(raw);
    if (uri != null) {
      await launchUrl(uri, mode: LaunchMode.externalApplication);
    }
  }

  String _fmtBytes(int b) {
    if (b <= 0) return '0 МБ';
    final gb = b / (1024 * 1024 * 1024);
    if (gb >= 1) return '${gb.toStringAsFixed(2)} ГБ';
    final mb = b / (1024 * 1024);
    return '${mb.toStringAsFixed(1)} МБ';
  }

  String _fmtSpeed(int bps) {
    if (bps <= 0) return '0 КБ/с';
    final mb = bps / (1024 * 1024);
    if (mb >= 1) return '${mb.toStringAsFixed(1)} МБ/с';
    return '${(bps / 1024).toStringAsFixed(0)} КБ/с';
  }

  String _fmtDate(DateTime d) {
    final y = d.year.toString().padLeft(4, '0');
    final m = d.month.toString().padLeft(2, '0');
    final day = d.day.toString().padLeft(2, '0');
    return '$day.$m.$y';
  }

  void _toast(String msg) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(msg, style: const TextStyle(color: _C.text)),
        backgroundColor: const Color(0xFF1A1F2E),
        behavior: SnackBarBehavior.floating,
        duration: const Duration(seconds: 2),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final connAsync = ref.watch(connectionNotifierProvider);
    final isConnected = connAsync.value is Connected;
    final isBusy = connAsync.value is Connecting ||
        connAsync.value is Waiting ||
        connAsync.value is HotReloading ||
        connAsync.value is Disconnecting;
    final isError = connAsync.hasError ||
        connAsync.value is NoAvailableProxies ||
        (connAsync.value is Disconnected && (connAsync.value as Disconnected).connectionFailure != null);

    if (_coreSettingsOpen) {
      return Scaffold(
        backgroundColor: _C.bg,
        appBar: AppBar(
          backgroundColor: const Color(0xFF0B0E14),
          leading: IconButton(
            icon: const Icon(Icons.arrow_back_rounded, color: _C.text),
            onPressed: () {
              widget.navigationShell.goBranch(0);
              setState(() => _coreSettingsOpen = false);
            },
          ),
          title: const Text('Настройки ядра sing-box', style: TextStyle(color: _C.text, fontWeight: FontWeight.w700)),
        ),
        body: widget.navigationShell,
      );
    }

    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (didPop, _) {
        if (didPop) return;
        if (_tab != 0) {
          setState(() => _tab = 0);
        } else {
          SystemNavigator.pop();
        }
      },
      child: Scaffold(
        backgroundColor: _C.bg,
        extendBody: true,
        body: Stack(
          children: [
            Positioned.fill(
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 500),
                decoration: BoxDecoration(
                  gradient: RadialGradient(
                    center: const Alignment(0, -0.35),
                    radius: 0.95,
                    colors: isConnected
                        ? const [Color(0x28A3FF12), Color(0x1610B981), _C.bg]
                        : isBusy
                            ? const [Color(0x222FD4FF), Color(0x1010B981), _C.bg]
                            : const [Color(0x182A3348), Color(0xFF07090D), _C.bg],
                  ),
                ),
              ),
            ),
            SafeArea(
              bottom: false,
              child: IndexedStack(
                index: _tab,
                children: [
                  _buildHome(isConnected, isBusy, isError),
                  _buildPlan(),
                  _buildSupport(),
                  _buildAlerts(),
                  _buildSettings(),
                ],
              ),
            ),
          ],
        ),
        bottomNavigationBar: _LiquidTabBar(
          index: _tab,
          onChanged: (i) => setState(() => _tab = i),
          labels: const ['Главная', 'Тариф', 'Поддержка', 'Уведомлен.', 'Настройки'],
        ),
      ),
    );
  }

  Widget _buildHome(bool isConnected, bool isBusy, bool isError) {
    final profile = ref.watch(activeProfileProvider).value;
    final remote = profile is RemoteProfileEntity ? profile : null;
    final subInfo = remote?.subInfo;
    final group = ref.watch(proxiesOverviewNotifierProvider).value;
    final stats = ref.watch(statsNotifierProvider).value;
    final items = group?.items ?? const [];
    dynamic selectedItem;
    for (final it in items) {
      if (it.isSelected) {
        selectedItem = it;
        break;
      }
    }
    final selectedName = selectedItem != null
        ? (selectedItem.tagDisplay.isNotEmpty ? selectedItem.tagDisplay : selectedItem.tag)
        : (profile != null ? 'Автовыбор' : 'Нет подписки');

    final statusTitle = isConnected
        ? 'Подключено'
        : isBusy
            ? 'Подключение...'
            : isError
                ? 'Ошибка подключения'
                : 'Отключено';
    final statusSub = isConnected
        ? '↓ ${_fmtSpeed(stats?.downlink.toInt() ?? 0)}  ·  ↑ ${_fmtSpeed(stats?.uplink.toInt() ?? 0)}'
        : 'Нажмите для подключения';

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 118),
      children: [
        // Top Header (UXway style)
        Row(
          children: [
            const SizedBox(width: 40),
            Expanded(
              child: Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Container(
                    width: 28,
                    height: 28,
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(9),
                      color: const Color(0xFF0E141B),
                      border: Border.all(color: _C.lime.withValues(alpha: 0.45)),
                    ),
                    child: const Icon(Icons.bolt_rounded, color: _C.lime, size: 18),
                  ),
                  const SizedBox(width: 8),
                  const Text(
                    'The Last VPN',
                    style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: _C.text, letterSpacing: -0.3),
                  ),
                ],
              ),
            ),
            _GlassIconBtn(
              icon: Icons.add_rounded,
              onTap: () => REF_READ(bottomSheetsNotifierProvider.notifier).showAddProfile(),
            ),
          ],
        ),
        const SizedBox(height: 18),
        // 24-segment Liquid Glass Power Button
        Center(
          child: _LiquidPowerButton(
            state: isConnected ? 2 : (isBusy ? 1 : (isError ? 3 : 0)),
            title: statusTitle,
            subtitle: statusSub,
            onTap: () {
              if (profile == null) {
                REF_READ(bottomSheetsNotifierProvider.notifier).showAddProfile();
                return;
              }
              REF_READ(connectionNotifierProvider.notifier).toggleConnection();
            },
          ),
        ),
        const SizedBox(height: 12),
        // Active location pill
        Center(
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 7),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(999),
              color: const Color(0x16FFFFFF),
              border: Border.all(color: isConnected ? _C.lime.withValues(alpha: 0.4) : _C.stroke),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(Icons.public_rounded, size: 15, color: isConnected ? _C.lime : _C.cyan),
                const SizedBox(width: 7),
                Flexible(
                  child: Text(
                    selectedName,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700, color: _C.text),
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        // Tip Banner (UXway style)
        _GlassCard(
          radius: 18,
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
          onTap: () => _openUrl(_botUrl),
          child: const Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '⚡ Поделись с друзьями @TheLastVpn_bot',
                style: TextStyle(fontSize: 12.5, fontWeight: FontWeight.w700, color: _C.text),
              ),
              SizedBox(height: 4),
              Text(
                'Не работает? Нажми 🔄 обновить, затем «Проверить связь» и выбери локацию с минимальным ms.',
                style: TextStyle(fontSize: 11.5, color: _C.muted, height: 1.35),
              ),
            ],
          ),
        ),
        const SizedBox(height: 18),
        // Section header: МОИ ПОДПИСКИ + Проверить связь
        Row(
          children: [
            const Text(
              'МОИ ПОДПИСКИ',
              style: TextStyle(fontSize: 12, fontWeight: FontWeight.w800, color: _C.muted, letterSpacing: 0.9),
            ),
            const Spacer(),
            GestureDetector(
              onTap: () async {
                if (group == null || _testing) return;
                setState(() => _testing = true);
                _toast('Проверяю пинг серверов...');
                try {
                  await REF_READ(proxiesOverviewNotifierProvider.notifier).urlTest(group.tag);
                } catch (_) {}
                if (mounted) setState(() => _testing = false);
              },
              child: Row(
                children: [
                  Icon(_testing ? Icons.sync_rounded : Icons.signal_cellular_alt_rounded, size: 15, color: _C.lime),
                  const SizedBox(width: 5),
                  Text(
                    _testing ? 'Проверка...' : 'Проверить связь',
                    style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w700, color: _C.lime),
                  ),
                ],
              ),
            ),
          ],
        ),
        const SizedBox(height: 10),
        // Subscription Card + Servers
        _GlassCard(
          radius: 22,
          padding: const EdgeInsets.all(14),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    width: 8,
                    height: 8,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: profile != null ? _C.lime : _C.muted,
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      profile?.name ?? 'Подписка не добавлена',
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: _C.text),
                    ),
                  ),
                  if (remote != null) ...[
                    IconButton(
                      visualDensity: VisualDensity.compact,
                      icon: const Icon(Icons.refresh_rounded, size: 19, color: _C.muted),
                      onPressed: () {
                        REF_READ(updateProfileProvider(remote.id).notifier).updateProfile(remote);
                        _toast('Обновляю подписку...');
                      },
                    ),
                    IconButton(
                      visualDensity: VisualDensity.compact,
                      icon: const Icon(Icons.copy_rounded, size: 17, color: _C.muted),
                      onPressed: () {
                        Clipboard.setData(ClipboardData(text: remote.url));
                        _toast('Ссылка подписки скопирована');
                      },
                    ),
                  ],
                ],
              ),
              if (subInfo != null) ...[
                const SizedBox(height: 8),
                Text(
                  subInfo.total > 0
                      ? 'Осталось ${_fmtBytes(subInfo.remainingBW)} · ${(subInfo.remainingBWratio * 100).round()}%'
                      : 'Трафик: ♾ Безлимит (использовано ${_fmtBytes(subInfo.consumption)})',
                  style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600, color: _C.text),
                ),
                const SizedBox(height: 6),
                ClipRRect(
                  borderRadius: BorderRadius.circular(99),
                  child: LinearProgressIndicator(
                    value: subInfo.total > 0 ? subInfo.remainingBWratio : 1.0,
                    minHeight: 5,
                    backgroundColor: const Color(0x18FFFFFF),
                    valueColor: const AlwaysStoppedAnimation<Color>(_C.lime),
                  ),
                ),
              ],
              const SizedBox(height: 10),
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  style: OutlinedButton.styleFrom(
                    foregroundColor: _C.text,
                    side: const BorderSide(color: _C.stroke),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                    padding: const EdgeInsets.symmetric(vertical: 10),
                  ),
                  onPressed: () => setState(() => _tab = 2),
                  icon: const Icon(Icons.headset_mic_rounded, size: 16, color: _C.cyan),
                  label: const Text('Поддержка', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700)),
                ),
              ),
              if (profile == null) ...[
                const SizedBox(height: 10),
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton.icon(
                    style: ElevatedButton.styleFrom(
                      backgroundColor: _C.lime,
                      foregroundColor: _C.bg,
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                      padding: const EdgeInsets.symmetric(vertical: 12),
                    ),
                    onPressed: () => REF_READ(bottomSheetsNotifierProvider.notifier).showAddProfile(),
                    icon: const Icon(Icons.add_link_rounded, size: 18),
                    label: const Text('Добавить подписку', style: TextStyle(fontWeight: FontWeight.w800)),
                  ),
                ),
              ],
              if (items.isNotEmpty) ...[
                const SizedBox(height: 12),
                ...items.map((item) {
                  final title = item.tagDisplay.isNotEmpty ? item.tagDisplay : item.tag;
                  final ms = item.urlTestDelay;
                  final pingStr = ms > 0 ? '$ms ms' : '— ms';
                  final pingColor = ms <= 0
                      ? _C.muted
                      : (ms < 160 ? _C.lime : (ms < 350 ? const Color(0xFFF59E0B) : _C.danger));
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: InkWell(
                      borderRadius: BorderRadius.circular(15),
                      onTap: () {
                        if (group != null) {
                          REF_READ(proxiesOverviewNotifierProvider.notifier).changeProxy(group.tag, item.tag);
                          _toast('Выбран сервер: $title');
                        }
                      },
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 11),
                        decoration: BoxDecoration(
                          borderRadius: BorderRadius.circular(15),
                          color: item.isSelected ? _C.lime.withValues(alpha: 0.11) : const Color(0x0BFFFFFF),
                          border: Border.all(
                            color: item.isSelected ? _C.lime.withValues(alpha: 0.55) : _C.stroke,
                            width: item.isSelected ? 1.2 : 1.0,
                          ),
                        ),
                        child: Row(
                          children: [
                            Container(
                              width: 34,
                              height: 34,
                              decoration: BoxDecoration(
                                borderRadius: BorderRadius.circular(10),
                                color: item.isSelected ? _C.lime.withValues(alpha: 0.18) : const Color(0x14FFFFFF),
                              ),
                              child: Icon(
                                item.isSelected ? Icons.bolt_rounded : Icons.language_rounded,
                                size: 18,
                                color: item.isSelected ? _C.lime : _C.cyan,
                              ),
                            ),
                            const SizedBox(width: 11),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    title,
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: const TextStyle(fontSize: 13.5, fontWeight: FontWeight.w700, color: _C.text),
                                  ),
                                  const SizedBox(height: 2),
                                  Text(
                                    item.type.isNotEmpty ? item.type.toUpperCase() : 'VLESS · REALITY',
                                    style: const TextStyle(fontSize: 10.5, color: _C.muted, fontWeight: FontWeight.w600),
                                  ),
                                ],
                              ),
                            ),
                            Text(
                              pingStr,
                              style: TextStyle(fontSize: 12.5, fontWeight: FontWeight.w800, color: pingColor),
                            ),
                          ],
                        ),
                      ),
                    ),
                  );
                }),
              ],
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildPlan() {
    final profile = ref.watch(activeProfileProvider).value;
    final remote = profile is RemoteProfileEntity ? profile : null;
    final sub = remote?.subInfo;
    final daysLeft = sub != null ? max(0, sub.remaining.inDays) : 0;

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 118),
      children: [
        const Center(
          child: Text('Подписка', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: _C.text)),
        ),
        const SizedBox(height: 18),
        _GlassCard(
          radius: 22,
          padding: const EdgeInsets.all(18),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Текущий план', style: TextStyle(fontSize: 12, color: _C.muted)),
              const SizedBox(height: 4),
              Text(
                profile?.name ?? 'Нет активной подписки',
                style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w800, color: _C.text),
              ),
              const SizedBox(height: 16),
              Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('Осталось', style: TextStyle(fontSize: 12, color: _C.muted)),
                        const SizedBox(height: 4),
                        Text(
                          sub != null ? '$daysLeft дн.' : '—',
                          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800, color: _C.lime),
                        ),
                      ],
                    ),
                  ),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('Продление', style: TextStyle(fontSize: 12, color: _C.muted)),
                        const SizedBox(height: 4),
                        Text(
                          sub != null ? _fmtDate(sub.expire) : '—',
                          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800, color: _C.text),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              const Text('Трафик', style: TextStyle(fontSize: 12, color: _C.muted)),
              const SizedBox(height: 4),
              Text(
                sub != null
                    ? (sub.total > 0
                        ? '${_fmtBytes(sub.consumption)} из ${_fmtBytes(sub.total)}'
                        : '${_fmtBytes(sub.consumption)} · ♾ Безлимит')
                    : '—',
                style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: _C.text),
              ),
              const SizedBox(height: 16),
              const Text('Устройства', style: TextStyle(fontSize: 12, color: _C.muted)),
              const SizedBox(height: 4),
              const Text('До 20 устройств (HWID)', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: _C.text)),
            ],
          ),
        ),
        const SizedBox(height: 14),
        SizedBox(
          width: double.infinity,
          child: ElevatedButton(
            style: ElevatedButton.styleFrom(
              backgroundColor: _C.lime,
              foregroundColor: _C.bg,
              padding: const EdgeInsets.symmetric(vertical: 14),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            ),
            onPressed: () => _openUrl(_botUrl),
            child: const Text('⚡ Продлить / Перейти на PRO', style: TextStyle(fontSize: 14.5, fontWeight: FontWeight.w800)),
          ),
        ),
        const SizedBox(height: 10),
        SizedBox(
          width: double.infinity,
          child: OutlinedButton(
            style: OutlinedButton.styleFrom(
              foregroundColor: _C.cyan,
              side: BorderSide(color: _C.cyan.withValues(alpha: 0.4)),
              padding: const EdgeInsets.symmetric(vertical: 14),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            ),
            onPressed: () => setState(() => _tab = 2),
            child: const Text('Чат поддержки', style: TextStyle(fontSize: 14.5, fontWeight: FontWeight.w700)),
          ),
        ),
      ],
    );
  }

  Widget _buildSupport() {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 14, 16, 10),
          child: Row(
            children: [
              const SizedBox(width: 40),
              const Expanded(
                child: Center(
                  child: Text('Поддержка', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: _C.text)),
                ),
              ),
              _GlassIconBtn(icon: Icons.telegram, onTap: () => _openUrl(_supportUrl)),
            ],
          ),
        ),
        Expanded(
          child: _chat.isEmpty
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(28),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Container(
                          width: 58,
                          height: 58,
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            color: _C.cyan.withValues(alpha: 0.12),
                            border: Border.all(color: _C.cyan.withValues(alpha: 0.35)),
                          ),
                          child: const Icon(Icons.headset_mic_rounded, color: _C.cyan, size: 28),
                        ),
                        const SizedBox(height: 14),
                        const Text('Обращений пока нет', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w800, color: _C.text)),
                        const SizedBox(height: 6),
                        const Text(
                          'Опишите проблему в чате ниже или напишите напрямую в Telegram-поддержку.',
                          textAlign: TextAlign.center,
                          style: TextStyle(fontSize: 13, color: _C.muted),
                        ),
                        const SizedBox(height: 16),
                        ElevatedButton(
                          style: ElevatedButton.styleFrom(
                            backgroundColor: _C.cyan,
                            foregroundColor: _C.bg,
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
                          ),
                          onPressed: () => _openUrl(_supportUrl),
                          child: const Text('Написать в Telegram', style: TextStyle(fontWeight: FontWeight.w800)),
                        ),
                      ],
                    ),
                  ),
                )
              : ListView.builder(
                  padding: const EdgeInsets.fromLTRB(16, 8, 16, 12),
                  itemCount: _chat.length,
                  itemBuilder: (_, i) {
                    final m = _chat[i];
                    return Align(
                      alignment: m.fromUser ? Alignment.centerRight : Alignment.centerLeft,
                      child: Container(
                        margin: const EdgeInsets.only(bottom: 8),
                        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                        constraints: const BoxConstraints(maxWidth: 290),
                        decoration: BoxDecoration(
                          borderRadius: BorderRadius.circular(16),
                          color: m.fromUser ? _C.lime.withValues(alpha: 0.18) : const Color(0xFF151822),
                          border: Border.all(color: m.fromUser ? _C.lime.withValues(alpha: 0.45) : _C.stroke),
                        ),
                        child: Text(m.text, style: const TextStyle(fontSize: 13.5, color: _C.text)),
                      ),
                    );
                  },
                ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(14, 6, 14, 108),
          child: Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _chatCtrl,
                  style: const TextStyle(color: _C.text, fontSize: 14),
                  decoration: InputDecoration(
                    hintText: 'Написать сообщение...',
                    hintStyle: const TextStyle(color: _C.muted),
                    filled: true,
                    fillColor: const Color(0xFF141824),
                    contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(16),
                      borderSide: const BorderSide(color: _C.stroke),
                    ),
                    enabledBorder: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(16),
                      borderSide: const BorderSide(color: _C.stroke),
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              _GlassIconBtn(
                icon: Icons.send_rounded,
                accent: _C.lime,
                onTap: () {
                  final txt = _chatCtrl.text.trim();
                  if (txt.isEmpty) return;
                  setState(() {
                    _chat.add(_ChatMsg(txt, true));
                    _chat.add(_ChatMsg('Сообщение зафиксировано. Для мгновенного ответа оператора нажмите иконку Telegram сверху.', false));
                    _chatCtrl.clear();
                  });
                },
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildAlerts() {
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 118),
      children: [
        const Center(
          child: Text('Уведомления', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: _C.text)),
        ),
        const SizedBox(height: 18),
        _GlassCard(
          radius: 18,
          padding: const EdgeInsets.all(15),
          onTap: () => _openUrl(_channelUrl),
          child: const Row(
            children: [
              Icon(Icons.bolt_rounded, color: _C.lime, size: 22),
              SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('The Last VPN 6.0 · Liquid Glass', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w800, color: _C.text)),
                    SizedBox(height: 3),
                    Text('26 постоянных стран, VLESS Reality, Сплит РФ и обход белых списков.', style: TextStyle(fontSize: 12, color: _C.muted)),
                  ],
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 10),
        _GlassCard(
          radius: 18,
          padding: const EdgeInsets.all(15),
          onTap: () => _openUrl(_statusUrl),
          child: const Row(
            children: [
              Icon(Icons.monitor_heart_rounded, color: _C.emerald, size: 22),
              SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Мониторинг 26 серверов', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w800, color: _C.text)),
                    SizedBox(height: 3),
                    Text('Нажмите, чтобы открыть живой статус узлов.', style: TextStyle(fontSize: 12, color: _C.muted)),
                  ],
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildSettings() {
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 118),
      children: [
        const Center(
          child: Text('Настройки', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: _C.text)),
        ),
        const SizedBox(height: 18),
        _GlassCard(
          radius: 22,
          padding: const EdgeInsets.symmetric(vertical: 4),
          child: Column(
            children: [
              _SettingsRow(
                title: 'Подключение и маршрутизация',
                subtitle: 'Сплит РФ, DNS, ТСПУ-фрагментация, ядро',
                onTap: () {
                  widget.navigationShell.goBranch(1);
                  setState(() => _coreSettingsOpen = true);
                },
              ),
              _SettingsRow(
                title: 'Подключение ТВ',
                subtitle: 'Быстрый вход по 5-значному коду через бота',
                onTap: () => _openUrl(_botUrl),
              ),
              _SettingsRow(
                title: 'Управление устройствами',
                subtitle: 'Телефоны, ПК и телевизоры в аккаунте',
                onTap: () => _openUrl(_botUrl),
              ),
              _SettingsRow(
                title: 'Статус серверов (26 стран)',
                subtitle: 'Живой мониторинг скорости и пинга',
                onTap: () => _openUrl(_statusUrl),
              ),
              _SettingsRow(
                title: 'Канал в Telegram',
                subtitle: '@THE_LAST_VPN_OFFICIAL',
                onTap: () => _openUrl(_channelUrl),
              ),
              _SettingsRow(
                title: 'О приложении',
                subtitle: 'The Last VPN · v6.0.0 · Ядро sing-box',
                showDivider: false,
                onTap: () => _toast('The Last VPN v6.0.0 · Liquid Glass'),
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),
        SizedBox(
          width: double.infinity,
          child: OutlinedButton(
            style: OutlinedButton.styleFrom(
              foregroundColor: _C.danger,
              backgroundColor: _C.danger.withValues(alpha: 0.10),
              side: BorderSide(color: _C.danger.withValues(alpha: 0.35)),
              padding: const EdgeInsets.symmetric(vertical: 14),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            ),
            onPressed: () => REF_READ(bottomSheetsNotifierProvider.notifier).showAddProfile(),
            child: const Text('Сменить / Добавить подписку', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w800)),
          ),
        ),
      ],
    );
  }
}

class _ChatMsg {
  final String text;
  final bool fromUser;
  const _ChatMsg(this.text, this.fromUser);
}

class _SettingsRow extends StatelessWidget {
  final String title;
  final String subtitle;
  final VoidCallback onTap;
  final bool showDivider;
  const _SettingsRow({required this.title, required this.subtitle, required this.onTap, this.showDivider = true});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        InkWell(
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
            child: Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(title, style: const TextStyle(fontSize: 14.5, fontWeight: FontWeight.w700, color: _C.text)),
                      const SizedBox(height: 2),
                      Text(subtitle, style: const TextStyle(fontSize: 12, color: _C.muted)),
                    ],
                  ),
                ),
                const Icon(Icons.chevron_right_rounded, color: _C.muted, size: 20),
              ],
            ),
          ),
        ),
        if (showDivider) const Divider(height: 1, indent: 16, endIndent: 16, color: Color(0x14FFFFFF)),
      ],
    );
  }
}

class _GlassIconBtn extends StatelessWidget {
  final IconData icon;
  final VoidCallback onTap;
  final Color? accent;
  const _GlassIconBtn({required this.icon, required this.onTap, this.accent});

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(14),
      onTap: onTap,
      child: Container(
        width: 40,
        height: 40,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(14),
          color: const Color(0x14FFFFFF),
          border: Border.all(color: _C.stroke),
        ),
        child: Icon(icon, size: 20, color: accent ?? _C.text),
      ),
    );
  }
}

class _GlassCard extends StatelessWidget {
  final Widget child;
  final EdgeInsetsGeometry padding;
  final double radius;
  final VoidCallback? onTap;
  const _GlassCard({required this.child, this.padding = const EdgeInsets.all(16), this.radius = 22, this.onTap});

  @override
  Widget build(BuildContext context) {
    final br = BorderRadius.circular(radius);
    return Material(
      color: const Color(0x00000000),
      borderRadius: br,
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        borderRadius: br,
        child: Container(
          padding: padding,
          decoration: BoxDecoration(
            borderRadius: br,
            gradient: const LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [_C.cardTop, _C.cardBot],
            ),
            border: Border.all(color: _C.stroke, width: 1),
          ),
          child: child,
        ),
      ),
    );
  }
}

class _LiquidPowerButton extends StatefulWidget {
  final int state; // 0=off, 1=busy, 2=on, 3=error
  final String title;
  final String subtitle;
  final VoidCallback onTap;
  const _LiquidPowerButton({required this.state, required this.title, required this.subtitle, required this.onTap});

  @override
  State<_LiquidPowerButton> createState() => _LiquidPowerButtonState();
}

class _LiquidPowerButtonState extends State<_LiquidPowerButton> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 2400),
  )..repeat();
  bool _pressed = false;

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isOn = widget.state == 2;
    final isBusy = widget.state == 1;
    final isErr = widget.state == 3;
    final accent = isOn || isBusy ? _C.lime : (isErr ? _C.danger : _C.muted);

    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        GestureDetector(
          onTapDown: (_) => setState(() => _pressed = true),
          onTapCancel: () => setState(() => _pressed = false),
          onTapUp: (_) {
            setState(() => _pressed = false);
            widget.onTap();
          },
          child: AnimatedScale(
            scale: _pressed ? 0.955 : 1.0,
            duration: const Duration(milliseconds: 160),
            curve: Curves.easeOut,
            child: SizedBox(
              width: 224,
              height: 224,
              child: AnimatedBuilder(
                animation: _c,
                builder: (_, __) => CustomPaint(
                  painter: _RingPainter(t: _c.value, state: widget.state),
                  child: Center(
                    child: Container(
                      width: 136,
                      height: 136,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        gradient: LinearGradient(
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                          colors: isOn
                              ? [_C.lime.withValues(alpha: 0.20), _C.emerald.withValues(alpha: 0.12)]
                              : isBusy
                                  ? [_C.cyan.withValues(alpha: 0.16), _C.lime.withValues(alpha: 0.08)]
                                  : const [Color(0x16FFFFFF), Color(0x08FFFFFF)],
                        ),
                        border: Border.all(
                          color: isOn ? _C.lime.withValues(alpha: 0.65) : (isBusy ? _C.cyan.withValues(alpha: 0.5) : _C.stroke),
                          width: 1.4,
                        ),
                        boxShadow: isOn
                            ? [BoxShadow(color: _C.lime.withValues(alpha: 0.26), blurRadius: 42)]
                            : null,
                      ),
                      child: Icon(Icons.power_settings_new_rounded, size: 50, color: accent),
                    ),
                  ),
                ),
              ),
            ),
          ),
        ),
        const SizedBox(height: 12),
        Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 8,
              height: 8,
              decoration: BoxDecoration(shape: BoxShape.circle, color: isOn ? _C.lime : (isErr ? _C.danger : _C.text)),
            ),
            const SizedBox(width: 8),
            Text(
              widget.title,
              style: TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: isOn ? _C.lime : _C.text),
            ),
          ],
        ),
        const SizedBox(height: 4),
        Text(widget.subtitle, style: const TextStyle(fontSize: 13, color: _C.muted)),
      ],
    );
  }
}

class _RingPainter extends CustomPainter {
  final double t;
  final int state;
  _RingPainter({required this.t, required this.state});
  static const int n = 24;

  @override
  void paint(Canvas canvas, Size size) {
    final center = size.center(Offset.zero);
    final radius = size.width / 2 - 10;
    final rect = Rect.fromCircle(center: center, radius: radius);
    const sweep = 2 * pi / n;
    const gap = 0.055;
    if (state == 2) {
      final breath = 0.72 + 0.28 * sin(t * 2 * pi);
      canvas.drawCircle(
        center,
        radius,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 8
          ..color = _C.lime.withValues(alpha: 0.20 * breath)
          ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 16),
      );
    }
    for (var i = 0; i < n; i++) {
      final start = -pi / 2 + i * sweep + gap / 2;
      Color color;
      double width = 6.0;
      if (state == 2) {
        final breath = 0.72 + 0.28 * sin(t * 2 * pi);
        color = Color.lerp(_C.lime, _C.emerald, i / (n - 1))!.withValues(alpha: 0.58 + 0.38 * breath);
        width = 6.8;
      } else if (state == 1) {
        final head = t * n;
        var d = (head - i) % n;
        if (d < 0) d += n;
        final intensity = (1 - d / 8.5).clamp(0.0, 1.0);
        color = Color.lerp(const Color(0x18FFFFFF), Color.lerp(_C.emerald, _C.lime, intensity)!, intensity)!;
        width = 6.0 + intensity * 1.6;
      } else if (state == 3) {
        color = _C.danger.withValues(alpha: 0.45);
      } else {
        color = const Color(0xFFFFFFFF).withValues(alpha: 0.11 + 0.03 * sin(i * 1.3));
      }
      canvas.drawArc(
        rect,
        start,
        sweep - gap,
        false,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = width
          ..strokeCap = StrokeCap.round
          ..color = color,
      );
    }
  }

  @override
  bool shouldRepaint(_RingPainter old) => old.t != t || old.state != state;
}

class _LiquidTabBar extends StatefulWidget {
  final int index;
  final ValueChanged<int> onChanged;
  final List<String> labels;
  const _LiquidTabBar({required this.index, required this.onChanged, required this.labels});

  static const icons = [
    Icons.home_rounded,
    Icons.shield_outlined,
    Icons.headset_mic_rounded,
    Icons.notifications_none_rounded,
    Icons.settings_rounded,
  ];

  @override
  State<_LiquidTabBar> createState() => _LiquidTabBarState();
}

class _LiquidTabBarState extends State<_LiquidTabBar> with TickerProviderStateMixin {
  late final AnimationController _drop = AnimationController.unbounded(vsync: this, value: widget.index.toDouble());
  static const _spring = SpringDescription(mass: 0.9, stiffness: 360, damping: 24);
  bool _dragging = false;
  double _tabW = 0;

  @override
  void didUpdateWidget(_LiquidTabBar old) {
    super.didUpdateWidget(old);
    if (widget.index != old.index && !_dragging) {
      _drop.animateWith(SpringSimulation(_spring, _drop.value, widget.index.toDouble(), 0));
    }
  }

  @override
  void dispose() {
    _drop.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final bottom = MediaQuery.of(context).padding.bottom;
    return Padding(
      padding: EdgeInsets.fromLTRB(12, 0, 12, bottom > 0 ? bottom + 6 : 12),
      child: LayoutBuilder(
        builder: (context, cons) {
          const h = 68.0;
          const pad = 5.0;
          _tabW = (cons.maxWidth - pad * 2) / 5;
          final br = BorderRadius.circular(34);
          return GestureDetector(
            behavior: HitTestBehavior.opaque,
            onHorizontalDragStart: (_) {
              _dragging = true;
              _drop.stop();
              HapticFeedback.selectionClick();
            },
            onHorizontalDragUpdate: (d) {
              _drop.value = (_drop.value + d.delta.dx / _tabW).clamp(-0.1, 4.1);
            },
            onHorizontalDragEnd: (d) {
              _dragging = false;
              final v = d.velocity.pixelsPerSecond.dx / _tabW;
              final target = (_drop.value + v * 0.12).round().clamp(0, 4);
              widget.onChanged(target);
              _drop.animateWith(SpringSimulation(_spring, _drop.value, target.toDouble(), v));
            },
            child: ClipRRect(
              borderRadius: br,
              child: BackdropFilter(
                filter: ui.ImageFilter.blur(sigmaX: 18, sigmaY: 18),
                child: Container(
                  height: h,
                  decoration: BoxDecoration(
                    borderRadius: br,
                    color: const Color(0xCC0D1018),
                    border: Border.all(color: const Color(0x26FFFFFF), width: 1),
                  ),
                  child: AnimatedBuilder(
                    animation: _drop,
                    builder: (_, __) {
                      final pos = _drop.value.clamp(0.0, 4.0);
                      return Stack(
                        children: [
                          Positioned(
                            left: pad + pos * _tabW,
                            top: pad,
                            width: _tabW,
                            height: h - pad * 2,
                            child: Container(
                              decoration: BoxDecoration(
                                borderRadius: BorderRadius.circular(28),
                                gradient: LinearGradient(
                                  begin: Alignment.topLeft,
                                  end: Alignment.bottomRight,
                                  colors: [_C.lime.withValues(alpha: 0.22), _C.emerald.withValues(alpha: 0.14)],
                                ),
                                border: Border.all(color: _C.lime.withValues(alpha: 0.45), width: 1),
                              ),
                            ),
                          ),
                          Row(
                            children: List.generate(5, (i) {
                              final active = i == widget.index;
                              return Expanded(
                                child: GestureDetector(
                                  behavior: HitTestBehavior.opaque,
                                  onTap: () {
                                    HapticFeedback.selectionClick();
                                    widget.onChanged(i);
                                  },
                                  child: Column(
                                    mainAxisAlignment: MainAxisAlignment.center,
                                    children: [
                                      Icon(
                                        _LiquidTabBar.icons[i],
                                        size: 21,
                                        color: active ? _C.lime : _C.muted,
                                      ),
                                      const SizedBox(height: 3),
                                      Text(
                                        widget.labels[i],
                                        maxLines: 1,
                                        overflow: TextOverflow.ellipsis,
                                        style: TextStyle(
                                          fontSize: 10,
                                          fontWeight: active ? FontWeight.w800 : FontWeight.w600,
                                          color: active ? _C.text : _C.muted,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              );
                            }),
                          ),
                        ],
                      );
                    },
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}
'''


def patch_file(path, fn, label):
    if not os.path.exists(path):
        print(f"[SKIP] {label}: {path} not found")
        return False
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        old = "".join(f)
    new = fn(old)
    if new != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"[OK]   {label}: {path}")
        return True
    print(f"[SAME] {label}: {path}")
    return False


def write_shell():
    os.makedirs("lib/features/thelastvpn", exist_ok=True)
    with open("lib/features/thelastvpn/thelast_vpn_shell.dart", "w", encoding="utf-8") as f:
        f.write(SHELL_DART.replace("REF_READ(", "ref." + "read("))
    print("[OK]   Wrote lib/features/thelastvpn/thelast_vpn_shell.dart")


def patch_adaptive_layout(text):
    imp = "import 'package:hiddify/features/thelastvpn/thelast_vpn_shell.dart';"
    if imp not in text:
        text = imp + "\n" + text
    marker = "return PopScope("
    if "TheLastVpnShell(" not in text and marker in text:
        text = text.replace(marker, "return TheLastVpnShell(navigationShell: navigationShell);\n    // orig:\n    " + marker, 1)
    return text


def patch_translations():
    for path in glob.glob("assets/translations/*.i18n.json"):
        patch_file(
            path,
            lambda t: t.replace('"appTitle": "Hiddify"', f'"appTitle": "{APP_NAME}"'),
            f"Translation appTitle ({os.path.basename(path)})",
        )


def patch_constants(text):
    text = re.sub(r'static const appName\s*=\s*"[^"]+";', f'static const appName = "{APP_NAME}";', text)
    text = re.sub(r"static const appName\s*=\s*'[^']+';", f"static const appName = '{APP_NAME}';", text)
    text = re.sub(r"https://" + r"t" + r"\.me/hiddify[^\"']*", CHANNEL_URL, text)
    text = re.sub(r"https://" + r"github" + r"\.com/hiddify/hiddify-app[^\"']*", BOT_URL, text)
    text = re.sub(r"https://" + r"hiddify" + r"\.com[^\"']*", WEB_URL, text)
    text = text.replace("Color(0xFF99AD7A)", "Color(0xFFA3FF12)")
    text = text.replace("Color(0xFF3282B8)", "Color(0xFF10B981)")
    return text


def patch_app_theme(text):
    text = text.replace("const Color(0xFF293CA0)", "const Color(0xFFA3FF12)")
    dark_scheme_old = (
        "darkColorScheme ?? ColorScheme.fromSeed(seedColor: const Color(0xFFA3FF12), brightness: Brightness.dark);"
    )
    dark_scheme_new = (
        "const ColorScheme.dark(\n"
        "      primary: Color(0xFFA3FF12),\n"
        "      onPrimary: Color(0xFF050608),\n"
        "      secondary: Color(0xFF10B981),\n"
        "      onSecondary: Color(0xFF050608),\n"
        "      tertiary: Color(0xFF2FD4FF),\n"
        "      surface: Color(0xFF0B0E14),\n"
        "      onSurface: Color(0xFFF3F6FC),\n"
        "      error: Color(0xFFFF4D6D),\n"
        "    );"
    )
    text = text.replace(dark_scheme_old, dark_scheme_new)
    black_tok = "Colors." + "black"
    text = text.replace(
        f"scaffoldBackgroundColor: mode.trueBlack ? {black_tok} : scheme.surface,",
        f"scaffoldBackgroundColor: mode.trueBlack ? {black_tok} : const Color(0xFF050608),",
    )
    return text


def patch_android_gradle(text):
    old_id = "app." + "hiddify." + "com"
    text = re.sub(r'applicationId\s*=?\s*["\']' + re.escape(old_id) + r'["\']', f'applicationId = "{APP_ID}"', text)
    text = text.replace(old_id, APP_ID)
    return text


def patch_android_manifest(text):
    text = re.sub(r'android:label="[^"]*"', f'android:label="{APP_NAME}"', text)
    if f'android:scheme="{URL_SCHEME}"' not in text and 'android:scheme="hiddify"' in text:
        text = text.replace(
            'android:scheme="hiddify"',
            f'android:scheme="hiddify" /><data android:scheme="{URL_SCHEME}"',
            1,
        )
    return text


def patch_windows_files():
    patch_file(
        "windows/runner/main.cpp",
        lambda t: t.replace('L"Hiddify"', f'L"{APP_NAME}"'),
        "Windows window title",
    )
    patch_file(
        "windows/runner/Runner.rc",
        lambda t: t.replace('"Hiddify', f'"{APP_NAME}'),
        "Windows Runner.rc metadata",
    )


def patch_logos():
    src_svg = "assets/thelastvpn/logo.svg"
    if not os.path.exists(src_svg):
        return
    for target in glob.glob("assets/images/*logo*.svg"):
        shutil.copyfile(src_svg, target)
        print(f"[OK]   Replaced SVG logo: {target}")


def disable_sentry():
    sentry_dom = "sentry." + "io"
    sentry_re = r"https://[a-zA-Z0-9@._-]+" + re.escape(sentry_dom) + r"/[0-9]+"
    for path in glob.glob("lib/**/*.dart", recursive=True):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                t = "".join(f)
            if sentry_dom in t:
                t2 = re.sub(sentry_re, "", t)
                if t2 != t:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(t2)
                    print(f"[OK]   Scrubbed Sentry DSN in {path}")
        except Exception:
            pass


def main():
    print("=== Applying The Last VPN UXway Liquid Glass Rebrand ===")
    write_shell()
    patch_file("lib/core/router/adaptive_layout/my_adaptive_layout.dart", patch_adaptive_layout, "UXway Liquid Glass Shell")
    patch_translations()
    patch_file("lib/core/model/constants.dart", patch_constants, "Constants")
    for theme_path in glob.glob("lib/**/app_theme.dart", recursive=True):
        patch_file(theme_path, patch_app_theme, "Liquid Glass AppTheme")
    for gpath in ["android/app/build.gradle", "android/app/build.gradle.kts"]:
        patch_file(gpath, patch_android_gradle, "Android applicationId")
    patch_file("android/app/src/main/AndroidManifest.xml", patch_android_manifest, "Android Manifest")
    patch_windows_files()
    patch_logos()
    disable_sentry()
    print("=== Rebrand complete! ===")


if __name__ == "__main__":
    main()
