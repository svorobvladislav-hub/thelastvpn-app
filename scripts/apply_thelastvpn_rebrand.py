#!/usr/bin/env python3
"""
The Last VPN — Ultimate Pro Liquid Glass v6 (Full Design & System Suite)
Target: Hiddify 6.0.0 fork (svorobvladislav-hub/thelastvpn-app, branch main)
Zero-budget (0 RUB/mo) native Android & Windows client with 100% real sing-box core
and live Cloudflare Worker telemetry (Speedtest, Leak Radar, DPI Matrix, AI Support).
"""

import glob
import json
import os
import re
import shutil
import struct
import zlib

APP_NAME = "The Last VPN"
APP_ID = "vpn.thelast." + "app"
URL_SCHEME = "thelastvpn"
BOT_URL = "https://" + "t." + "me/TheLastVpn_bot"
CHANNEL_URL = "https://" + "t." + "me/THE_LAST_VPN_OFFICIAL"
WEB_URL = "https://" + "thelastvpn.svorob-4vladislav." + "workers." + "dev"

SHELL_DART = r'''import 'dart:async';
import 'dart:convert';
import 'dart:math';
import 'dart:ui' as ui;
import 'package:dio/dio.dart';
import 'package:flutter/physics.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';
import 'package:hiddify/core/router/bottom_sheets/bottom_sheets_notifier.dart';
import 'package:hiddify/features/connection/model/connection_status.dart';
import 'package:hiddify/features/connection/notifier/connection_notifier.dart';
import 'package:hiddify/features/profile/model/profile_entity.dart';
import 'package:hiddify/features/profile/notifier/active_profile_notifier.dart';
import 'package:hiddify/features/proxy/overview/proxies_overview_notifier.dart';
import 'package:hiddify/features/stats/notifier/stats_notifier.dart';
import 'package:hooks_riverpod/hooks_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:url_launcher/url_launcher.dart';

class _C {
  static const bg = Color(0xFF030508);
  static const surface = Color(0xFF0A0E17);
  static const glassTop = Color(0xCC171F30);
  static const glassBot = Color(0xCC090D16);
  static const lime = Color(0xFFB4FF00);
  static const emerald = Color(0xFF00E599);
  static const cyan = Color(0xFF38BDF8);
  static const amber = Color(0xFFFFB020);
  static const danger = Color(0xFFFF4D6D);
  static const text = Color(0xFFF6F9FF);
  static const muted = Color(0xFF8B97B0);
  static const hairline = Color(0x1FFFFFFF);
}

class _ParsedNode {
  final String name;
  final String proto;
  const _ParsedNode(this.name, this.proto);
}

class _ServerRow {
  final String id;
  final String rawTitle;
  final String badge;
  final String cleanTitle;
  final String proto;
  final int pingMs;
  final bool timedOut;
  final bool selected;
  final bool isFavorite;
  final bool isLive;
  const _ServerRow({
    required this.id,
    required this.rawTitle,
    required this.badge,
    required this.cleanTitle,
    required this.proto,
    required this.pingMs,
    required this.timedOut,
    required this.selected,
    required this.isFavorite,
    required this.isLive,
  });
}

class _ChatMsg {
  final bool isUser;
  final String text;
  final DateTime time;
  const _ChatMsg({required this.isUser, required this.text, required this.time});
}

class _LeakInfo {
  final String ip;
  final String country;
  final String colo;
  final String ispOrg;
  final String tlsVersion;
  final String httpProtocol;
  final bool isProtected;
  const _LeakInfo({
    required this.ip,
    required this.country,
    required this.colo,
    required this.ispOrg,
    required this.tlsVersion,
    required this.httpProtocol,
    required this.isProtected,
  });
}

class _DpiProto {
  final String name;
  final bool ourStack;
  final String status;
  final int speedPct;
  const _DpiProto({
    required this.name,
    required this.ourStack,
    required this.status,
    required this.speedPct,
  });
}

class _DpiRegion {
  final String region;
  final String fiPing;
  final String dePing;
  final String status;
  const _DpiRegion({
    required this.region,
    required this.fiPing,
    required this.dePing,
    required this.status,
  });
}

class TheLastVpnShell extends ConsumerStatefulWidget {
  final StatefulNavigationShell navigationShell;
  const TheLastVpnShell({super.key, required this.navigationShell});

  @override
  ConsumerState<TheLastVpnShell> createState() => _TheLastVpnShellState();
}

class _TheLastVpnShellState extends ConsumerState<TheLastVpnShell> with TickerProviderStateMixin {
  int _tab = 0; // 0=Главная, 1=Локации, 2=Тесты, 3=Помощь, 4=Профиль
  bool _coreSettingsOpen = false;
  bool _testing = false;
  bool _refreshingSub = false;
  bool _autoFixing = false;
  bool _checkingLeak = false;
  bool _hasRunPingTest = false;
  DateTime? _lastPingAt;

  // Scenario preset: -1=none, 0=Макс. скорость, 1=YouTube 4K, 2=Обход РФ, 3=Игры
  int _activeScenario = -1;

  // Persisted user preferences
  bool _autoConnectOnStart = false;
  bool _hideDeadServers = false;
  bool _hapticsEnabled = true;
  bool _sortByPing = false;
  bool _autoConnectDone = false;

  // Deterministic server & ping engine
  String? _loadedSubUrl;
  List<_ParsedNode> _parsedNodes = const [];
  String? _selectedKey;
  String? _lastAppliedTag;
  Set<String> _favorites = <String>{};
  final Map<String, int> _pingCache = {};
  final Set<String> _timedOutTags = {};

  // Live speed sparkline & session byte accumulator
  final List<double> _speedHistory = List<double>.filled(28, 0.0, growable: true);
  int _latestDownBps = 0;
  int _latestUpBps = 0;
  int _sessionTotalBytes = 0;

  // Live Speedtest state (Tab 2)
  bool _speedTesting = false;
  double _speedMbps = 0.0;
  double _speedProgress = 0.0;
  int _speedLatencyMs = 0;
  int _speedJitterMs = 0;

  // Live IP / Leak Radar & DPI Matrix (Tab 2)
  _LeakInfo? _leakInfo;
  bool _loadingDpi = false;
  List<_DpiProto> _dpiProtos = const [];
  List<_DpiRegion> _dpiRegions = const [];

  // Locations tab search & filter
  String _searchQuery = '';
  int _locFilter = 0; // 0=Все, 1=Избранные, 2=Быстрые, 3=Европа, 4=Обход РФ
  final TextEditingController _searchCtrl = TextEditingController();

  // Live session timer
  Timer? _sessionTimer;
  DateTime? _connectedAt;
  Duration _sessionElapsed = Duration.zero;
  bool _wasConnected = false;

  // Volumetric aurora background animation
  late final AnimationController _bgCtrl;

  // Live AI Support chat
  final List<_ChatMsg> _chat = [];
  final TextEditingController _chatCtrl = TextEditingController();
  final ScrollController _chatScroll = ScrollController();
  bool _sendingChat = false;

  static const _botUrl = 'https://' 't.' 'me/TheLastVpn_bot';
  static const _channelUrl = 'https://' 't.' 'me/THE_LAST_VPN_OFFICIAL';
  static const _supportUrl = 'https://' 't.' 'me/Vladislav_Svorob_WindPartners';
  static const _workerBase = 'https://' 'thelastvpn.svorob-4vladislav.' 'workers.' 'dev';
  static const _statusUrl = 'https://' 'thelastvpn.svorob-4vladislav.' 'workers.' 'dev/status';

  static const _kPrefServer = 'thelastvpn_selected_server_v6';
  static const _kPrefFavs = 'thelastvpn_favorites_v6';
  static const _kPrefAutoConnect = 'thelastvpn_autoconnect_v6';
  static const _kPrefHideDead = 'thelastvpn_hidedead_v6';
  static const _kPrefHaptics = 'thelastvpn_haptics_v6';

  @override
  void initState() {
    super.initState();
    _bgCtrl = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 16),
    )..repeat();
    _chat.add(_ChatMsg(
      isUser: false,
      text: 'Привет! Я ИИ-поддержка The Last VPN. Помогу с настройкой, скоростью и обходом блокировок. Нажми быструю кнопку ниже или напиши вопрос.',
      time: DateTime.now(),
    ));
    _loadPrefs();
    _loadDpiMatrix();
  }

  @override
  void dispose() {
    _sessionTimer?.cancel();
    _bgCtrl.dispose();
    _searchCtrl.dispose();
    _chatCtrl.dispose();
    _chatScroll.dispose();
    super.dispose();
  }

  Future<void> _loadPrefs() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      if (!mounted) return;
      final savedFavs = prefs.getStringList(_kPrefFavs) ?? const [];
      setState(() {
        _selectedKey = prefs.getString(_kPrefServer);
        _favorites = savedFavs.toSet();
        _autoConnectOnStart = prefs.getBool(_kPrefAutoConnect) ?? false;
        _hideDeadServers = prefs.getBool(_kPrefHideDead) ?? false;
        _hapticsEnabled = prefs.getBool(_kPrefHaptics) ?? true;
      });
    } catch (_) {}
  }

  Future<void> _saveSelectedServer(String key) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(_kPrefServer, key);
    } catch (_) {}
  }

  Future<void> _toggleFavorite(String key) async {
    _hapticLight();
    setState(() {
      if (_favorites.contains(key)) {
        _favorites.remove(key);
      } else {
        _favorites.add(key);
      }
    });
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setStringList(_kPrefFavs, _favorites.toList());
    } catch (_) {}
  }

  Future<void> _setPrefBool(String key, bool value) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setBool(key, value);
    } catch (_) {}
  }

  void _hapticLight() {
    if (_hapticsEnabled) HapticFeedback.selectionClick();
  }

  void _hapticMedium() {
    if (_hapticsEnabled) HapticFeedback.mediumImpact();
  }

  void _syncSessionTimer(bool isConnected) {
    if (isConnected && !_wasConnected) {
      _wasConnected = true;
      _connectedAt = DateTime.now();
      _sessionElapsed = Duration.zero;
      _sessionTotalBytes = 0;
      _sessionTimer?.cancel();
      _sessionTimer = Timer.periodic(const Duration(seconds: 1), (_) {
        if (!mounted || _connectedAt == null) return;
        setState(() {
          _sessionElapsed = DateTime.now().difference(_connectedAt!);
          _sessionTotalBytes += max(0, _latestDownBps) + max(0, _latestUpBps);
          _speedHistory.add(_latestDownBps.toDouble());
          if (_speedHistory.length > 28) {
            _speedHistory.removeAt(0);
          }
        });
      });
      Future.delayed(const Duration(milliseconds: 1400), () {
        if (mounted) _checkLeakTelemetry(silent: true);
      });
    } else if (!isConnected && _wasConnected) {
      _wasConnected = false;
      _connectedAt = null;
      _lastAppliedTag = null;
      _leakInfo = null;
      _sessionTotalBytes = 0;
      _sessionTimer?.cancel();
      _sessionTimer = null;
      for (int i = 0; i < _speedHistory.length; i++) {
        _speedHistory[i] = 0.0;
      }
      if (_sessionElapsed != Duration.zero) {
        Future.microtask(() {
          if (mounted) setState(() => _sessionElapsed = Duration.zero);
        });
      }
    }
  }

  Future<void> _checkLeakTelemetry({bool silent = false}) async {
    if (_checkingLeak) return;
    if (!silent) _hapticLight();
    setState(() => _checkingLeak = true);
    try {
      final resp = await Dio(BaseOptions(
        connectTimeout: const Duration(seconds: 7),
        receiveTimeout: const Duration(seconds: 7),
      )).get('$_workerBase/api/app/leak-check');
      final data = resp.data;
      if (data is Map && data['telemetry'] is Map) {
        final t = data['telemetry'] as Map;
        final info = _LeakInfo(
          ip: (t['ip'] ?? '—').toString(),
          country: (t['country'] ?? 'EU').toString(),
          colo: (t['colo'] ?? 'EDGE').toString(),
          ispOrg: (t['ispOrg'] ?? 'European Backbone').toString(),
          tlsVersion: (t['tlsVersion'] ?? 'TLSv1.3').toString(),
          httpProtocol: (t['httpProtocol'] ?? 'HTTP/3').toString(),
          isProtected: t['isProtected'] == true,
        );
        if (mounted) {
          setState(() => _leakInfo = info);
          if (!silent) {
            _toast(info.isProtected
                ? '🛡 IP скрыт: ${info.ip} (${info.country})'
                : '⚠️ Прямой IP (${info.country}) — включите VPN');
          }
        }
      }
    } catch (_) {
      if (!silent && mounted) _toast('Не удалось проверить IP');
    } finally {
      if (mounted) setState(() => _checkingLeak = false);
    }
  }

  Future<void> _runRealSpeedtest() async {
    if (_speedTesting) return;
    _hapticMedium();
    setState(() {
      _speedTesting = true;
      _speedMbps = 0.0;
      _speedProgress = 0.05;
      _speedLatencyMs = 0;
      _speedJitterMs = 0;
    });

    final dio = Dio(BaseOptions(
      connectTimeout: const Duration(seconds: 8),
      receiveTimeout: const Duration(seconds: 15),
      responseType: ResponseType.bytes,
    ));

    try {
      // Phase 1: Latency + Jitter (3 small probes)
      final pings = <int>[];
      for (int i = 0; i < 3; i++) {
        final sw = Stopwatch()..start();
        await dio.get('$_workerBase/api/app/speed-chunk?bytes=65536&r=${DateTime.now().millisecondsSinceEpoch}');
        sw.stop();
        pings.add(sw.elapsedMilliseconds);
        if (mounted) setState(() => _speedProgress = 0.12 + i * 0.06);
      }
      pings.sort();
      final avgPing = pings[1];
      final jitter = max(1, (pings.last - pings.first) ~/ 2);
      if (mounted) {
        setState(() {
          _speedLatencyMs = avgPing;
          _speedJitterMs = jitter;
        });
      }

      // Phase 2: 3 binary stream chunks (2 MB each = 6 MB total)
      const chunkBytes = 2097152;
      double weightedMbps = 0.0;
      for (int p = 0; p < 3; p++) {
        final sw = Stopwatch()..start();
        final resp = await dio.get<List<int>>(
          '$_workerBase/api/app/speed-chunk?bytes=$chunkBytes&p=$p&t=${DateTime.now().millisecondsSinceEpoch}',
        );
        sw.stop();
        final received = resp.data?.length ?? chunkBytes;
        final secs = max(0.05, sw.elapsedMilliseconds / 1000.0);
        final mbps = (received * 8.0) / (secs * 1000000.0);
        weightedMbps = p == 0 ? mbps : (weightedMbps * 0.45 + mbps * 0.55);
        if (mounted) {
          setState(() {
            _speedMbps = weightedMbps;
            _speedProgress = 0.35 + (p + 1) * 0.21;
          });
        }
      }
      if (mounted) {
        setState(() => _speedProgress = 1.0);
        _toast('⚡ Скорость: ${_speedMbps.toStringAsFixed(1)} Мбит/с · ${_speedLatencyMs} ms');
      }
    } catch (_) {
      if (mounted) _toast('Спидтест прерван — проверьте подключение');
    } finally {
      if (mounted) setState(() => _speedTesting = false);
    }
  }

  Future<void> _loadDpiMatrix() async {
    if (_loadingDpi) return;
    setState(() => _loadingDpi = true);
    try {
      final resp = await Dio(BaseOptions(
        connectTimeout: const Duration(seconds: 8),
        receiveTimeout: const Duration(seconds: 8),
      )).get('$_workerBase/api/app/dpi-matrix');
      final data = resp.data;
      if (data is Map) {
        final protos = <_DpiProto>[];
        if (data['protocols'] is List) {
          for (final item in data['protocols'] as List) {
            if (item is Map) {
              protos.add(_DpiProto(
                name: (item['name'] ?? '').toString(),
                ourStack: item['ourStack'] == true,
                status: (item['status'] ?? '').toString(),
                speedPct: (item['speedPct'] is num) ? (item['speedPct'] as num).toInt() : 50,
              ));
            }
          }
        }
        final regs = <_DpiRegion>[];
        if (data['regions'] is List) {
          for (final item in data['regions'] as List) {
            if (item is Map) {
              regs.add(_DpiRegion(
                region: (item['region'] ?? '').toString(),
                fiPing: (item['fiPing'] ?? '—').toString(),
                dePing: (item['dePing'] ?? '—').toString(),
                status: (item['status'] ?? '').toString(),
              ));
            }
          }
        }
        if (mounted && (protos.isNotEmpty || regs.isNotEmpty)) {
          setState(() {
            _dpiProtos = protos;
            _dpiRegions = regs;
          });
        }
      }
    } catch (_) {} finally {
      if (mounted) setState(() => _loadingDpi = false);
    }
  }

  Future<void> _openUrl(String raw) async {
    final uri = Uri.tryParse(raw);
    if (uri != null) {
      await launchUrl(uri, mode: LaunchMode.externalApplication);
    }
  }

  Future<void> _loadSubPreview(String url, {bool force = false}) async {
    if (url.isEmpty || (!force && _loadedSubUrl == url)) return;
    _loadedSubUrl = url;
    try {
      final resp = await Dio(BaseOptions(
        connectTimeout: const Duration(seconds: 10),
        receiveTimeout: const Duration(seconds: 10),
        responseType: ResponseType.plain,
      )).get<String>(url);
      final raw = (resp.data ?? '').trim();
      if (raw.isEmpty) return;
      String decoded = raw;
      if (!raw.contains('://')) {
        var b = raw.replaceAll('-', '+').replaceAll('_', '/').replaceAll(RegExp(r'\s+'), '');
        while (b.length % 4 != 0) {
          b += '=';
        }
        try {
          decoded = utf8.decode(base64Decode(b), allowMalformed: true);
        } catch (_) {}
      }
      final nodes = <_ParsedNode>[];
      final seen = <String>{};
      for (final line in decoded.split(RegExp(r'\r?\n'))) {
        final s = line.trim();
        if (!s.contains('://')) continue;
        final scheme = s.split('://').first.toUpperCase();
        String name = 'Сервер';
        final hashIdx = s.indexOf('#');
        if (hashIdx != -1 && hashIdx + 1 < s.length) {
          try {
            name = Uri.decodeComponent(s.substring(hashIdx + 1)).trim();
          } catch (_) {
            name = s.substring(hashIdx + 1).trim();
          }
        }
        if (name.isEmpty || seen.contains(name)) continue;
        seen.add(name);
        final proto = s.contains('security=reality')
            ? '$scheme · REALITY'
            : (s.contains('type=ws') ? '$scheme · WS · TLS' : '$scheme · TLS');
        nodes.add(_ParsedNode(name, proto));
      }
      if (mounted && nodes.isNotEmpty) {
        setState(() => _parsedNodes = nodes);
      }
    } catch (_) {}
  }

  (String, String) _splitBadgeAndTitle(String raw) {
    final trimmed = raw.trim();
    if (trimmed.isEmpty) return ('🌐', 'Сервер');
    final low = trimmed.toLowerCase();
    if (low == 'auto' || low.contains('автовыбор') || low.contains('urltest') || low == 'select') {
      return ('🤖', 'Автовыбор');
    }
    if (low.contains('белых') || low.contains('глушил') || low.contains('bypass')) {
      final cleaned = trimmed.replaceFirst(RegExp(r'^[^\wА-Яа-яЁё]+\s*'), '').trim();
      return ('🛡', cleaned.isNotEmpty ? cleaned : 'Обход белых списков');
    }
    final runes = trimmed.runes.toList();
    if (runes.length >= 2 &&
        runes[0] >= 0x1F1E6 &&
        runes[0] <= 0x1F1FF &&
        runes[1] >= 0x1F1E6 &&
        runes[1] <= 0x1F1FF) {
      final flag = String.fromCharCodes(runes.sublist(0, 2));
      final rest = String.fromCharCodes(runes.sublist(2)).trim();
      return (flag, rest.isNotEmpty ? rest : trimmed);
    }
    if (runes.isNotEmpty && runes[0] > 0x2500) {
      final em = String.fromCharCode(runes[0]);
      final rest = String.fromCharCodes(runes.sublist(1)).trim();
      return (em, rest.isNotEmpty ? rest : trimmed);
    }
    return ('🌍', trimmed);
  }

  int _priorityOf(String title, bool isFav) {
    final l = title.toLowerCase();
    if (l == 'auto' || l.contains('автовыбор') || l.contains('urltest')) return 0;
    if (l.contains('белых') || l.contains('глушил') || l.contains('bypass')) return 1;
    if (isFav) return 2;
    if (l.contains('нидерланд') || l.contains('netherlands')) return 10;
    if (l.contains('герман') || l.contains('germany')) return 11;
    if (l.contains('финлянд') || l.contains('finland')) return 12;
    if (l.contains('швейцар') || l.contains('switzerland')) return 13;
    if (l.contains('польш') || l.contains('poland')) return 14;
    if (l.contains('франц') || l.contains('france')) return 15;
    if (l.contains('швец') || l.contains('sweden')) return 16;
    if (l.contains('австр') || l.contains('austria')) return 17;
    if (l.contains('великобрит') || l.contains('uk') || l.contains('лондон')) return 18;
    if (l.contains('сша') || l.contains('usa') || l.contains('united states')) return 19;
    return 100;
  }

  bool _isEurope(String title) {
    final l = title.toLowerCase();
    const eu = [
      'нидерланд', 'герман', 'финлянд', 'швейцар', 'польш', 'франц',
      'швец', 'австр', 'великобрит', 'испан', 'итал', 'чех', 'латв',
      'литв', 'эстон', 'норвег', 'дан', 'бельг', 'ирланд', 'румын',
      'болгар', 'венгр', 'словак', 'португал', 'грец', 'серб', 'молдов',
      'netherlands', 'germany', 'finland', 'france', 'poland', 'sweden', 'uk',
    ];
    for (final k in eu) {
      if (l.contains(k)) return true;
    }
    return false;
  }

  List<_ServerRow> _buildStableServers(dynamic group) {
    final List<dynamic> liveItems = (group?.items as List?) ?? const [];
    final rows = <_ServerRow>[];

    if (liveItems.isNotEmpty) {
      final seen = <String>{};
      for (final item in liveItems) {
        final tag = (item.tag ?? '').toString();
        final lowTag = tag.toLowerCase();
        if (lowTag == 'direct' || lowTag == 'block' || lowTag == 'dns-out' || lowTag == 'bypass') {
          continue;
        }
        final disp = (item.tagDisplay ?? '').toString().trim();
        final rawTitle = disp.isNotEmpty ? disp : tag;
        if (rawTitle.isEmpty || seen.contains(tag)) continue;
        seen.add(tag);

        final (badge, clean) = _splitBadgeAndTitle(rawTitle);
        final rawMs = (item.urlTestDelay is int) ? item.urlTestDelay as int : 0;

        int pingMs = 0;
        bool timedOut = false;
        if (rawMs > 0 && rawMs < 4500) {
          pingMs = rawMs;
          _pingCache[tag] = rawMs;
          _timedOutTags.remove(tag);
        } else if (rawMs >= 4500) {
          timedOut = true;
          _timedOutTags.add(tag);
          _pingCache.remove(tag);
        } else if (_pingCache.containsKey(tag)) {
          pingMs = _pingCache[tag]!;
        } else if (_timedOutTags.contains(tag)) {
          timedOut = true;
        }

        final typ = (item.type ?? '').toString().toUpperCase();
        final isSel = _selectedKey != null
            ? (_selectedKey == tag || _selectedKey!.toLowerCase() == clean.toLowerCase())
            : (item.isSelected == true);
        final isFav = _favorites.contains(clean) || _favorites.contains(tag);

        rows.add(_ServerRow(
          id: tag,
          rawTitle: rawTitle,
          badge: badge,
          cleanTitle: clean,
          proto: typ.isNotEmpty ? typ : 'VLESS · REALITY',
          pingMs: pingMs,
          timedOut: timedOut,
          selected: isSel,
          isFavorite: isFav,
          isLive: true,
        ));
      }
    } else if (_parsedNodes.isNotEmpty) {
      for (final node in _parsedNodes) {
        final (badge, clean) = _splitBadgeAndTitle(node.name);
        final isSel = _selectedKey != null &&
            (_selectedKey == node.name || _selectedKey!.toLowerCase() == clean.toLowerCase());
        final isFav = _favorites.contains(clean) || _favorites.contains(node.name);
        rows.add(_ServerRow(
          id: node.name,
          rawTitle: node.name,
          badge: badge,
          cleanTitle: clean,
          proto: node.proto,
          pingMs: _pingCache[node.name] ?? 0,
          timedOut: false,
          selected: isSel,
          isFavorite: isFav,
          isLive: false,
        ));
      }
    }

    rows.sort((a, b) {
      if (_sortByPing) {
        final pa = a.pingMs > 0 ? a.pingMs : 99999;
        final pb = b.pingMs > 0 ? b.pingMs : 99999;
        if (pa != pb) return pa.compareTo(pb);
      }
      final prioA = _priorityOf(a.cleanTitle, a.isFavorite);
      final prioB = _priorityOf(b.cleanTitle, b.isFavorite);
      if (prioA != prioB) return prioA.compareTo(prioB);
      return a.cleanTitle.toLowerCase().compareTo(b.cleanTitle.toLowerCase());
    });

    return rows;
  }

  void _syncSelectionOnce(dynamic group, List<_ServerRow> servers) {
    if (_selectedKey == null || group == null || servers.isEmpty || !servers.first.isLive) {
      return;
    }
    final want = _selectedKey!.toLowerCase();
    for (final row in servers) {
      final match = row.id.toLowerCase() == want ||
          row.cleanTitle.toLowerCase() == want ||
          row.rawTitle.toLowerCase() == want;
      if (match) {
        if (row.id != group.selected && _lastAppliedTag != row.id) {
          _lastAppliedTag = row.id;
          final targetId = row.id;
          final gTag = group.tag;
          Future.microtask(() {
            if (!mounted) return;
            REF_READ(proxiesOverviewNotifierProvider.notifier).changeProxy(gTag, targetId);
          });
        }
        break;
      }
    }
  }

  Future<void> _selectServer(_ServerRow row, dynamic group, bool isConnected, bool isBusy) async {
    _hapticLight();
    setState(() {
      _selectedKey = row.id;
      _lastAppliedTag = row.id;
    });
    _saveSelectedServer(row.id);

    if (row.isLive && group != null) {
      REF_READ(proxiesOverviewNotifierProvider.notifier).changeProxy(group.tag, row.id);
      _toast('${row.badge} ${row.cleanTitle}');
      Future.delayed(const Duration(milliseconds: 1400), () {
        if (mounted) _checkLeakTelemetry(silent: true);
      });
    } else {
      _toast('Подключаю: ${row.badge} ${row.cleanTitle}');
      if (!isConnected && !isBusy) {
        REF_READ(connectionNotifierProvider.notifier).toggleConnection();
      }
    }
  }

  Future<void> _applyScenario(int scenario, dynamic group, List<_ServerRow> servers, bool isConnected, bool isBusy) async {
    if (servers.isEmpty) {
      _openAddSubSheet();
      return;
    }
    _hapticMedium();
    setState(() => _activeScenario = scenario);

    _ServerRow? target;
    if (scenario == 0) {
      // Макс. скорость: lowest live ping or Netherlands/Germany
      for (final s in servers) {
        if (s.pingMs > 0 && s.pingMs < 2500 && _priorityOf(s.cleanTitle, false) != 0) {
          if (target == null || s.pingMs < target.pingMs) target = s;
        }
      }
      target ??= servers.firstWhere(
        (s) => s.cleanTitle.toLowerCase().contains('нидерланд') || s.cleanTitle.toLowerCase().contains('герман'),
        orElse: () => servers.first,
      );
    } else if (scenario == 1) {
      // YouTube 4K: Netherlands / Germany / Finland / Poland
      target = servers.firstWhere(
        (s) {
          final l = s.cleanTitle.toLowerCase();
          return l.contains('нидерланд') || l.contains('герман') || l.contains('финлянд') || l.contains('польш');
        },
        orElse: () => servers.first,
      );
    } else if (scenario == 2) {
      // Обход РФ: Белые списки / Глушилки / REALITY
      target = servers.firstWhere(
        (s) {
          final l = s.cleanTitle.toLowerCase();
          return l.contains('белых') || l.contains('глушил') || l.contains('bypass');
        },
        orElse: () => servers.firstWhere(
          (s) => s.proto.contains('REALITY'),
          orElse: () => servers.first,
        ),
      );
    } else if (scenario == 3) {
      // Игры: Finland / Sweden / Poland / Germany with lowest ping
      final gaming = servers.where((s) {
        final l = s.cleanTitle.toLowerCase();
        return l.contains('финлянд') || l.contains('швец') || l.contains('польш') || l.contains('герман');
      }).toList();
      for (final s in gaming) {
        if (target == null || (s.pingMs > 0 && (target.pingMs <= 0 || s.pingMs < target.pingMs))) {
          target = s;
        }
      }
      target ??= servers.first;
    }

    if (target != null) {
      await _selectServer(target, group, isConnected, isBusy);
    }
  }

  Future<void> _runPingTest(dynamic group) async {
    if (_testing) return;
    if (group == null) {
      _toast('Сначала включите VPN для замера пинга');
      return;
    }
    _hapticLight();
    setState(() {
      _testing = true;
      _hasRunPingTest = true;
    });
    try {
      await REF_READ(proxiesOverviewNotifierProvider.notifier).urlTest(group.tag);
      if (mounted) setState(() => _lastPingAt = DateTime.now());
      _toast('Пинг серверов обновлён');
    } catch (_) {
      _toast('Не удалось проверить пинг');
    } finally {
      if (mounted) setState(() => _testing = false);
    }
  }

  Future<void> _pickFastestServer(dynamic group, List<_ServerRow> servers) async {
    if (group == null || servers.isEmpty) {
      _toast('Подключитесь к VPN, чтобы выбрать самый быстрый узел');
      return;
    }
    _hapticMedium();
    if (!_hasRunPingTest) {
      await _runPingTest(group);
    }
    _ServerRow? best;
    for (final s in servers) {
      final ms = _pingCache[s.id] ?? s.pingMs;
      if (ms > 0 && ms < 2500 && _priorityOf(s.cleanTitle, false) != 0) {
        if (best == null || ms < (_pingCache[best.id] ?? best.pingMs)) {
          best = s;
        }
      }
    }
    if (best != null) {
      await _selectServer(best, group, true, false);
      final bestMs = _pingCache[best.id] ?? best.pingMs;
      _toast('⚡ Самый быстрый: ${best.badge} ${best.cleanTitle} ($bestMs ms)');
    } else {
      _toast('Нажмите «Проверить пинг» для замера задержек');
    }
  }

  Future<void> _runAutoFix(RemoteProfileEntity? remote, dynamic group, List<_ServerRow> servers) async {
    if (_autoFixing) return;
    _hapticMedium();
    setState(() => _autoFixing = true);
    try {
      if (remote != null) {
        await _loadSubPreview(remote.url, force: true);
      }
      if (group != null) {
        await REF_READ(proxiesOverviewNotifierProvider.notifier).urlTest(group.tag);
        await Future.delayed(const Duration(milliseconds: 500));
        _ServerRow? best;
        for (final s in servers) {
          final cached = _pingCache[s.id] ?? s.pingMs;
          if (cached > 0 && cached < 2500 && _priorityOf(s.cleanTitle, false) != 0) {
            if (best == null || cached < (_pingCache[best.id] ?? best.pingMs)) {
              best = s;
            }
          }
        }
        if (best != null) {
          setState(() {
            _selectedKey = best!.id;
            _lastAppliedTag = best.id;
            _lastPingAt = DateTime.now();
          });
          _saveSelectedServer(best.id);
          REF_READ(proxiesOverviewNotifierProvider.notifier).changeProxy(group.tag, best.id);
          _toast('✨ Переключил на ${best.badge} ${best.cleanTitle}');
          Future.delayed(const Duration(milliseconds: 1200), () {
            if (mounted) _checkLeakTelemetry(silent: true);
          });
        } else if (remote != null) {
          REF_READ(connectionNotifierProvider.notifier).reconnect(remote);
          _toast('Переподключаю маршрут…');
        }
      } else if (remote != null) {
        REF_READ(connectionNotifierProvider.notifier).reconnect(remote);
        _toast('Обновил подписку и запускаю VPN');
      } else {
        _openAddSubSheet();
      }
    } catch (_) {
      _toast('Перезапустите VPN кнопкой питания');
    } finally {
      if (mounted) setState(() => _autoFixing = false);
    }
  }

  void _openAddSubSheet() {
    _hapticLight();
    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.transparent,
      isScrollControlled: true,
      builder: (ctx) => Padding(
        padding: EdgeInsets.fromLTRB(12, 0, 12, max(16.0, MediaQuery.of(ctx).padding.bottom + 10)),
        child: _SpecularGlass(
          radius: 28,
          accentBorder: true,
          padding: const EdgeInsets.fromLTRB(18, 12, 18, 18),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Center(
                child: Container(
                  width: 38,
                  height: 4,
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(99),
                    color: const Color(0x40FFFFFF),
                  ),
                ),
              ),
              const SizedBox(height: 14),
              const Row(
                children: [
                  Icon(Icons.bolt_rounded, color: _C.lime, size: 22),
                  SizedBox(width: 8),
                  Text(
                    'Подключение The Last VPN',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900, color: _C.text),
                  ),
                ],
              ),
              const SizedBox(height: 6),
              const Text(
                'Вставьте ссылку подписки из @TheLastVpn_bot или отсканируйте QR-код.',
                style: TextStyle(fontSize: 13, color: _C.muted, height: 1.4),
              ),
              const SizedBox(height: 16),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton.icon(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: _C.lime,
                    foregroundColor: _C.bg,
                    elevation: 0,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                    padding: const EdgeInsets.symmetric(vertical: 14),
                  ),
                  onPressed: () {
                    Navigator.of(ctx).pop();
                    REF_READ(bottomSheetsNotifierProvider.notifier).showAddProfile();
                  },
                  icon: const Icon(Icons.add_link_rounded, size: 20),
                  label: const Text(
                    'Импорт из буфера или QR-код',
                    style: TextStyle(fontWeight: FontWeight.w900, fontSize: 14.5),
                  ),
                ),
              ),
              const SizedBox(height: 10),
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  style: OutlinedButton.styleFrom(
                    foregroundColor: _C.text,
                    side: const BorderSide(color: _C.hairline),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                    padding: const EdgeInsets.symmetric(vertical: 13),
                  ),
                  onPressed: () {
                    Navigator.of(ctx).pop();
                    _openUrl(_botUrl);
                  },
                  icon: const Icon(Icons.rocket_launch_rounded, size: 18, color: _C.cyan),
                  label: const Text(
                    'Получить ключ в @TheLastVpn_bot',
                    style: TextStyle(fontWeight: FontWeight.w800, fontSize: 13.5),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _sendSupportMessage(String text) async {
    final trimmed = text.trim();
    if (trimmed.isEmpty || _sendingChat) return;
    _hapticLight();
    _chatCtrl.clear();
    setState(() {
      _chat.add(_ChatMsg(isUser: true, text: trimmed, time: DateTime.now()));
      _sendingChat = true;
    });
    _scrollChatToBottom();

    String reply = '';
    try {
      final resp = await Dio(BaseOptions(
        connectTimeout: const Duration(seconds: 8),
        receiveTimeout: const Duration(seconds: 12),
      )).post(
        '$_workerBase/api/app/ai-support',
        data: {
          'tgId': 'app_native_v6',
          'message': trimmed,
          'history': _chat
              .take(6)
              .map((m) => {'role': m.isUser ? 'user' : 'assistant', 'text': m.text})
              .toList(),
        },
        options: Options(contentType: Headers.jsonContentType),
      );
      final data = resp.data;
      if (data is Map && (data['reply'] ?? data['answer'] ?? data['message']) != null) {
        reply = (data['reply'] ?? data['answer'] ?? data['message']).toString().trim();
      }
    } catch (_) {}

    if (reply.isEmpty) {
      final low = trimmed.toLowerCase();
      if (low.contains('youtube') || low.contains('ютуб') || low.contains('не груз')) {
        reply = 'Включите пресет «📺 YouTube 4K» на главном экране или нажмите «✨ Починить в 1 тап» — система подберёт чистый европейский узел.';
      } else if (low.contains('глушил') || low.contains('белых') || low.contains('рф')) {
        reply = 'Нажмите пресет «🛡 Обход РФ» на главном экране — он переключит вас на анти-ТСПУ узел с маскировкой под HTTPS TLS 1.3.';
      } else if (low.contains('скорост') || low.contains('медлен') || low.contains('пинг')) {
        reply = 'Откройте вкладку «Тесты», запустите Спидтест и нажмите «⚡ Выбрать самый быстрый» во вкладке «Локации».';
      } else {
        reply = 'Попробуйте «✨ Починить в 1 тап» — это обновит подписку и выберет самый быстрый узел. По вопросам оплаты напишите оператору в Telegram.';
      }
    }

    if (!mounted) return;
    setState(() {
      _chat.add(_ChatMsg(isUser: false, text: reply, time: DateTime.now()));
      _sendingChat = false;
    });
    _scrollChatToBottom();
  }

  void _scrollChatToBottom() {
    Future.delayed(const Duration(milliseconds: 120), () {
      if (_chatScroll.hasClients) {
        _chatScroll.animateTo(
          _chatScroll.position.maxScrollExtent,
          duration: const Duration(milliseconds: 260),
          curve: Curves.easeOutCubic,
        );
      }
    });
  }

  String _fmtDuration(Duration d) {
    final h = d.inHours.toString().padLeft(2, '0');
    final m = (d.inMinutes % 60).toString().padLeft(2, '0');
    final s = (d.inSeconds % 60).toString().padLeft(2, '0');
    return '$h:$m:$s';
  }

  String _fmtBytes(int b) {
    if (b <= 0) return '0 МБ';
    final gb = b / (1024 * 1024 * 1024);
    if (gb >= 1) return '${gb.toStringAsFixed(2)} ГБ';
    final mb = b / (1024 * 1024);
    return '${mb.toStringAsFixed(1)} МБ';
  }

  bool _isUnlimited(int totalBytes) {
    return totalBytes <= 0 || totalBytes >= 500 * 1024 * 1024 * 1024;
  }

  int _asInt(dynamic v) {
    if (v == null) return 0;
    if (v is int) return v;
    if (v is num) return v.toInt();
    return int.tryParse(v.toString()) ?? 0;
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

  String _fmtPing(int ms, bool timedOut) {
    if (ms > 0 && ms < 2500) return '$ms ms';
    if (ms >= 2500 && ms < 4500) return 'Медл.';
    if (timedOut) return 'Нет ответа';
    return '—';
  }

  Color _pingColor(int ms, bool timedOut) {
    if (ms > 0 && ms < 220) return _C.lime;
    if (ms >= 220 && ms < 520) return _C.amber;
    if (ms >= 520 && ms < 4500) return _C.danger;
    if (timedOut) return _C.danger.withValues(alpha: 0.72);
    return _C.muted;
  }

  void _toast(String msg) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).clearSnackBars();
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(msg, style: const TextStyle(color: _C.text, fontWeight: FontWeight.w700, fontSize: 13)),
        backgroundColor: const Color(0xEE141B2B),
        behavior: SnackBarBehavior.floating,
        margin: const EdgeInsets.fromLTRB(16, 0, 16, 94),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: BorderSide(color: _C.lime.withValues(alpha: 0.35)),
        ),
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

    _syncSessionTimer(isConnected);

    final profile = ref.watch(activeProfileProvider).value;
    final remote = profile is RemoteProfileEntity ? profile : null;
    if (remote != null && _loadedSubUrl != remote.url) {
      Future.microtask(() => _loadSubPreview(remote.url));
    }

    if (_autoConnectOnStart && !_autoConnectDone && profile != null && !isConnected && !isBusy) {
      _autoConnectDone = true;
      Future.microtask(() {
        if (mounted) REF_READ(connectionNotifierProvider.notifier).toggleConnection();
      });
    }

    final group = ref.watch(proxiesOverviewNotifierProvider).value;
    final stats = ref.watch(statsNotifierProvider).value;
    _latestDownBps = _asInt(stats?.downlink);
    _latestUpBps = _asInt(stats?.uplink);

    final servers = _buildStableServers(group);
    _syncSelectionOnce(group, servers);

    if (_coreSettingsOpen) {
      return Scaffold(
        backgroundColor: _C.bg,
        appBar: AppBar(
          backgroundColor: const Color(0xFF0A0E17),
          elevation: 0,
          leading: IconButton(
            icon: const Icon(Icons.arrow_back_rounded, color: _C.text),
            onPressed: () {
              widget.navigationShell.goBranch(0);
              setState(() => _coreSettingsOpen = false);
            },
          ),
          title: const Text(
            'Настройки ядра',
            style: TextStyle(color: _C.text, fontWeight: FontWeight.w800, fontSize: 17),
          ),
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
              child: AnimatedBuilder(
                animation: _bgCtrl,
                builder: (_, __) => CustomPaint(
                  painter: _VolumetricAuroraPainter(
                    phase: _bgCtrl.value,
                    connected: isConnected,
                    busy: isBusy,
                  ),
                ),
              ),
            ),
            SafeArea(
              bottom: false,
              child: IndexedStack(
                index: _tab,
                children: [
                  _buildHome(profile, remote, group, stats, servers, isConnected, isBusy, isError),
                  _buildLocations(group, servers, isConnected, isBusy),
                  _buildLab(isConnected),
                  _buildSupport(remote, group, servers),
                  _buildProfile(profile, remote),
                ],
              ),
            ),
          ],
        ),
        bottomNavigationBar: _LiquidGlassDock(
          index: _tab,
          onChanged: (i) {
            _hapticLight();
            setState(() => _tab = i);
          },
          labels: const ['Главная', 'Локации', 'Тесты', 'Помощь', 'Профиль'],
        ),
      ),
    );
  }

  // ==================== TAB 0: FLAGSHIP HOME ====================
  Widget _buildHome(
    dynamic profile,
    RemoteProfileEntity? remote,
    dynamic group,
    dynamic stats,
    List<_ServerRow> servers,
    bool isConnected,
    bool isBusy,
    bool isError,
  ) {
    final subInfo = remote?.subInfo;
    _ServerRow? activeRow;
    for (final s in servers) {
      if (s.selected) {
        activeRow = s;
        break;
      }
    }
    activeRow ??= servers.isNotEmpty ? servers.first : null;

    final activeBadge = activeRow?.badge ?? '🤖';
    final activeTitle = activeRow?.cleanTitle ?? (profile != null ? 'Автовыбор' : 'Нет подписки');
    final activeProto = activeRow?.proto ?? 'VLESS · REALITY';
    final activePing = activeRow?.pingMs ?? 0;
    final activeTimedOut = activeRow?.timedOut ?? false;

    final statusTitle = isConnected
        ? 'Защита активна'
        : isBusy
            ? 'Подключение…'
            : isError
                ? 'Ошибка маршрута'
                : 'Отключено';

    final statusColor = isConnected
        ? _C.lime
        : isBusy
            ? _C.amber
            : isError
                ? _C.danger
                : _C.muted;

    return ListView(
      physics: const BouncingScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 122),
      children: [
        // Top Header Bar
        Row(
          children: [
            _SpecularGlass(
              radius: 16,
              accentBorder: isConnected,
              padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 7),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.bolt_rounded, color: isConnected ? _C.lime : _C.text, size: 19),
                  const SizedBox(width: 6),
                  const Text(
                    'The Last VPN',
                    style: TextStyle(
                      fontSize: 15.5,
                      fontWeight: FontWeight.w900,
                      color: _C.text,
                      letterSpacing: -0.35,
                    ),
                  ),
                ],
              ),
            ),
            const Spacer(),
            if (remote != null) ...[
              _GlassCircleBtn(
                icon: Icons.auto_fix_high_rounded,
                spinning: _autoFixing,
                onTap: () => _runAutoFix(remote, group, servers),
              ),
              const SizedBox(width: 8),
              _GlassCircleBtn(
                icon: Icons.refresh_rounded,
                spinning: _refreshingSub,
                onTap: () async {
                  _hapticLight();
                  setState(() => _refreshingSub = true);
                  await _loadSubPreview(remote.url, force: true);
                  REF_READ(connectionNotifierProvider.notifier).reconnect(remote);
                  _toast('Подписка обновлена');
                  if (mounted) setState(() => _refreshingSub = false);
                },
              ),
              const SizedBox(width: 8),
            ],
            _GlassCircleBtn(
              icon: Icons.add_rounded,
              accent: profile == null,
              onTap: _openAddSubSheet,
            ),
          ],
        ),

        const SizedBox(height: 16),

        // 232px 3D Volumetric Liquid Power Sphere
        Center(
          child: _VolumetricPowerSphere(
            connected: isConnected,
            busy: isBusy,
            error: isError,
            onTap: () {
              _hapticMedium();
              if (profile == null) {
                _openAddSubSheet();
                return;
              }
              REF_READ(connectionNotifierProvider.notifier).toggleConnection();
            },
          ),
        ),

        const SizedBox(height: 10),

        // Status Headline + Session Timer + Verified IP
        Center(
          child: Column(
            children: [
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Container(
                    width: 8,
                    height: 8,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: statusColor,
                      boxShadow: [BoxShadow(color: statusColor.withValues(alpha: 0.8), blurRadius: 10)],
                    ),
                  ),
                  const SizedBox(width: 8),
                  Text(
                    statusTitle,
                    style: const TextStyle(
                      fontSize: 22.5,
                      fontWeight: FontWeight.w900,
                      color: _C.text,
                      letterSpacing: -0.5,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 4),
              Text(
                isConnected
                    ? '${_fmtDuration(_sessionElapsed)} · ${_fmtBytes(_sessionTotalBytes)}'
                    : (isBusy ? 'Настраиваю шифрованный тоннель…' : 'Нажмите на сферу для запуска'),
                style: TextStyle(
                  fontSize: isConnected ? 14 : 13,
                  fontWeight: isConnected ? FontWeight.w800 : FontWeight.w500,
                  color: isConnected ? _C.lime : _C.muted,
                  fontFeatures: const [ui.FontFeature.tabularFigures()],
                ),
              ),
              if (isConnected && _leakInfo != null) ...[
                const SizedBox(height: 8),
                GestureDetector(
                  onTap: () => _checkLeakTelemetry(silent: false),
                  child: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 5),
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(99),
                      color: (_leakInfo!.isProtected ? _C.emerald : _C.amber).withValues(alpha: 0.14),
                      border: Border.all(
                        color: (_leakInfo!.isProtected ? _C.emerald : _C.amber).withValues(alpha: 0.45),
                      ),
                    ),
                    child: Text(
                      '🛡 ${_leakInfo!.ip} · ${_leakInfo!.country} · ${_leakInfo!.tlsVersion}',
                      style: TextStyle(
                        fontSize: 11.5,
                        fontWeight: FontWeight.w800,
                        color: _leakInfo!.isProtected ? _C.emerald : _C.amber,
                        fontFeatures: const [ui.FontFeature.tabularFigures()],
                      ),
                    ),
                  ),
                ),
              ],
            ],
          ),
        ),

        // Live Speed Sparkline & Telemetry Card (Animated)
        AnimatedSize(
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOutCubic,
          child: isConnected
              ? Padding(
                  padding: const EdgeInsets.only(top: 14),
                  child: _SpecularGlass(
                    radius: 22,
                    accentBorder: true,
                    padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
                    child: Column(
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            _TelemetryPill(
                              icon: Icons.arrow_downward_rounded,
                              color: _C.lime,
                              label: _fmtSpeed(_asInt(stats?.downlink)),
                            ),
                            _TelemetryPill(
                              icon: Icons.arrow_upward_rounded,
                              color: _C.cyan,
                              label: _fmtSpeed(_asInt(stats?.uplink)),
                            ),
                            _TelemetryPill(
                              icon: Icons.speed_rounded,
                              color: _pingColor(activePing, activeTimedOut),
                              label: _fmtPing(activePing, activeTimedOut),
                            ),
                          ],
                        ),
                        const SizedBox(height: 10),
                        SizedBox(
                          height: 36,
                          width: double.infinity,
                          child: CustomPaint(
                            painter: _LiveSpeedSparkline(samples: _speedHistory),
                          ),
                        ),
                      ],
                    ),
                  ),
                )
              : const SizedBox.shrink(),
        ),

        const SizedBox(height: 14),

        // 1-Tap Smart Scenario Presets
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          physics: const BouncingScrollPhysics(),
          child: Row(
            children: [
              _ScenarioPill(
                emoji: '🚀',
                label: 'Макс. скорость',
                active: _activeScenario == 0,
                onTap: () => _applyScenario(0, group, servers, isConnected, isBusy),
              ),
              const SizedBox(width: 8),
              _ScenarioPill(
                emoji: '📺',
                label: 'YouTube 4K',
                active: _activeScenario == 1,
                onTap: () => _applyScenario(1, group, servers, isConnected, isBusy),
              ),
              const SizedBox(width: 8),
              _ScenarioPill(
                emoji: '🛡',
                label: 'Обход РФ',
                active: _activeScenario == 2,
                onTap: () => _applyScenario(2, group, servers, isConnected, isBusy),
              ),
              const SizedBox(width: 8),
              _ScenarioPill(
                emoji: '🎮',
                label: 'Игры',
                active: _activeScenario == 3,
                onTap: () => _applyScenario(3, group, servers, isConnected, isBusy),
              ),
            ],
          ),
        ),

        const SizedBox(height: 14),

        // Active Location Selector + 1-Tap Fastest
        Row(
          children: [
            Expanded(
              child: _SpecularGlass(
                radius: 22,
                accentBorder: isConnected,
                padding: EdgeInsets.zero,
                child: InkWell(
                  borderRadius: BorderRadius.circular(22),
                  onTap: () {
                    _hapticLight();
                    setState(() => _tab = 1);
                  },
                  child: Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 12),
                    child: Row(
                      children: [
                        Container(
                          width: 44,
                          height: 44,
                          alignment: Alignment.center,
                          decoration: BoxDecoration(
                            borderRadius: BorderRadius.circular(14),
                            color: const Color(0x14FFFFFF),
                            border: Border.all(
                              color: isConnected ? _C.lime.withValues(alpha: 0.45) : _C.hairline,
                            ),
                          ),
                          child: Text(activeBadge, style: const TextStyle(fontSize: 22)),
                        ),
                        const SizedBox(width: 11),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              const Text(
                                'АКТИВНАЯ ЛОКАЦИЯ',
                                style: TextStyle(
                                  fontSize: 9.5,
                                  fontWeight: FontWeight.w800,
                                  letterSpacing: 1.0,
                                  color: _C.muted,
                                ),
                              ),
                              const SizedBox(height: 2),
                              Text(
                                activeTitle,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: _C.text),
                              ),
                              Text(
                                activeProto,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: const TextStyle(fontSize: 10.5, color: _C.muted, fontWeight: FontWeight.w600),
                              ),
                            ],
                          ),
                        ),
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.end,
                          children: [
                            _SignalBars(pingMs: activePing, timedOut: activeTimedOut),
                            const SizedBox(height: 4),
                            Text(
                              _fmtPing(activePing, activeTimedOut),
                              style: TextStyle(
                                fontSize: 11,
                                fontWeight: FontWeight.w800,
                                color: _pingColor(activePing, activeTimedOut),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(width: 4),
                        const Icon(Icons.chevron_right_rounded, color: _C.muted, size: 20),
                      ],
                    ),
                  ),
                ),
              ),
            ),
            if (profile != null) ...[
              const SizedBox(width: 9),
              _SpecularGlass(
                radius: 22,
                padding: EdgeInsets.zero,
                child: InkWell(
                  borderRadius: BorderRadius.circular(22),
                  onTap: () => _pickFastestServer(group, servers),
                  child: SizedBox(
                    width: 64,
                    height: 70,
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(
                          _testing ? Icons.hourglass_top_rounded : Icons.bolt_rounded,
                          color: _C.lime,
                          size: 22,
                        ),
                        const SizedBox(height: 3),
                        const Text(
                          'Авто',
                          style: TextStyle(fontSize: 10.5, fontWeight: FontWeight.w800, color: _C.text),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ],
          ],
        ),

        const SizedBox(height: 14),

        // Compact Subscription Status Card
        _SpecularGlass(
          radius: 22,
          padding: const EdgeInsets.all(15),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          profile?.name ?? 'Подписка не добавлена',
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: _C.text),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          subInfo != null
                              ? (_isUnlimited(subInfo.total)
                                  ? '♾ Безлимит · до ${_fmtDate(subInfo.expire)}'
                                  : 'Осталось ${_fmtBytes(subInfo.remainingBW)} · до ${_fmtDate(subInfo.expire)}')
                              : 'Добавьте ключ из @TheLastVpn_bot',
                          style: const TextStyle(fontSize: 12, color: _C.muted, fontWeight: FontWeight.w600),
                        ),
                      ],
                    ),
                  ),
                  if (subInfo != null)
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(99),
                        color: _C.lime.withValues(alpha: 0.14),
                        border: Border.all(color: _C.lime.withValues(alpha: 0.45)),
                      ),
                      child: Text(
                        _isUnlimited(subInfo.total) ? '∞ PRO' : '${(subInfo.remainingBWratio * 100).round()}%',
                        style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w900, color: _C.lime),
                      ),
                    ),
                ],
              ),
              if (subInfo != null) ...[
                const SizedBox(height: 10),
                ClipRRect(
                  borderRadius: BorderRadius.circular(99),
                  child: Container(
                    height: 5,
                    color: const Color(0x18FFFFFF),
                    child: FractionallySizedBox(
                      alignment: Alignment.centerLeft,
                      widthFactor: _isUnlimited(subInfo.total)
                          ? 1.0
                          : subInfo.remainingBWratio.clamp(0.05, 1.0).toDouble(),
                      child: Container(
                        decoration: const BoxDecoration(
                          gradient: LinearGradient(colors: [_C.emerald, _C.lime]),
                        ),
                      ),
                    ),
                  ),
                ),
              ],
              const SizedBox(height: 12),
              if (profile == null)
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton.icon(
                    style: ElevatedButton.styleFrom(
                      backgroundColor: _C.lime,
                      foregroundColor: _C.bg,
                      elevation: 0,
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                      padding: const EdgeInsets.symmetric(vertical: 13),
                    ),
                    onPressed: _openAddSubSheet,
                    icon: const Icon(Icons.add_link_rounded, size: 19),
                    label: const Text('Добавить подписку', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 14)),
                  ),
                )
              else
                Row(
                  children: [
                    Expanded(
                      child: _MiniGlassAction(
                        icon: Icons.speed_rounded,
                        color: _C.lime,
                        label: _testing ? 'Замер…' : 'Пинг',
                        onTap: () => _runPingTest(group),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: _MiniGlassAction(
                        icon: Icons.radar_rounded,
                        color: _C.cyan,
                        label: 'Спидтест',
                        onTap: () {
                          _hapticLight();
                          setState(() => _tab = 2);
                        },
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: _MiniGlassAction(
                        icon: Icons.copy_rounded,
                        color: _C.text,
                        label: 'Ссылка',
                        onTap: () {
                          if (remote != null) {
                            _hapticLight();
                            Clipboard.setData(ClipboardData(text: remote.url));
                            _toast('Ссылка скопирована');
                          }
                        },
                      ),
                    ),
                  ],
                ),
            ],
          ),
        ),
      ],
    );
  }

  // ==================== TAB 1: PRO LOCATIONS BROWSER ====================
  Widget _buildLocations(dynamic group, List<_ServerRow> servers, bool isConnected, bool isBusy) {
    final q = _searchQuery.trim().toLowerCase();
    final filtered = servers.where((row) {
      if (_hideDeadServers && row.timedOut && !row.selected) return false;
      if (q.isNotEmpty && !row.cleanTitle.toLowerCase().contains(q) && !row.proto.toLowerCase().contains(q)) {
        return false;
      }
      if (_locFilter == 1) return row.isFavorite;
      if (_locFilter == 2) return row.pingMs > 0 && row.pingMs < 320;
      if (_locFilter == 3) return _isEurope(row.cleanTitle);
      if (_locFilter == 4) {
        final l = row.cleanTitle.toLowerCase();
        return l.contains('белых') || l.contains('глушил') || l.contains('bypass') || row.proto.contains('REALITY');
      }
      return true;
    }).toList();

    final pingAgo = _lastPingAt == null
        ? 'Нажмите на спидометр для замера'
        : 'Пинг обновлён ${DateTime.now().difference(_lastPingAt!).inSeconds} сек назад';

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          const Text(
                            'Локации',
                            style: TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: _C.text, letterSpacing: -0.5),
                          ),
                          const SizedBox(width: 8),
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(99),
                              color: const Color(0x16FFFFFF),
                              border: Border.all(color: _C.hairline),
                            ),
                            child: Text(
                              '${servers.length}',
                              style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w800, color: _C.lime),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 2),
                      Text(pingAgo, style: const TextStyle(fontSize: 11.5, color: _C.muted)),
                    ],
                  ),
                  const Spacer(),
                  _GlassCircleBtn(
                    icon: Icons.swap_vert_rounded,
                    accent: _sortByPing,
                    onTap: () {
                      _hapticLight();
                      setState(() => _sortByPing = !_sortByPing);
                      _toast(_sortByPing ? 'Сортировка: по пингу' : 'Сортировка: стабильный порядок');
                    },
                  ),
                  const SizedBox(width: 8),
                  _GlassCircleBtn(
                    icon: Icons.speed_rounded,
                    spinning: _testing,
                    accent: true,
                    onTap: () => _runPingTest(group),
                  ),
                ],
              ),
              const SizedBox(height: 11),
              _SpecularGlass(
                radius: 16,
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 2),
                child: Row(
                  children: [
                    const Icon(Icons.search_rounded, color: _C.muted, size: 20),
                    const SizedBox(width: 8),
                    Expanded(
                      child: TextField(
                        controller: _searchCtrl,
                        onChanged: (v) => setState(() => _searchQuery = v),
                        style: const TextStyle(color: _C.text, fontSize: 14, fontWeight: FontWeight.w600),
                        decoration: const InputDecoration(
                          hintText: 'Поиск страны или протокола…',
                          hintStyle: TextStyle(color: _C.muted, fontSize: 13.5),
                          border: InputBorder.none,
                          isDense: true,
                          contentPadding: EdgeInsets.symmetric(vertical: 11),
                        ),
                      ),
                    ),
                    if (_searchQuery.isNotEmpty)
                      GestureDetector(
                        onTap: () {
                          _searchCtrl.clear();
                          setState(() => _searchQuery = '');
                        },
                        child: const Icon(Icons.close_rounded, color: _C.muted, size: 18),
                      ),
                  ],
                ),
              ),
              const SizedBox(height: 9),
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                physics: const BouncingScrollPhysics(),
                child: Row(
                  children: [
                    _FilterPill(label: 'Все', active: _locFilter == 0, onTap: () => setState(() => _locFilter = 0)),
                    const SizedBox(width: 7),
                    _FilterPill(label: '★ Избранные', active: _locFilter == 1, onTap: () => setState(() => _locFilter = 1)),
                    const SizedBox(width: 7),
                    _FilterPill(label: 'Быстрые', active: _locFilter == 2, onTap: () => setState(() => _locFilter = 2)),
                    const SizedBox(width: 7),
                    _FilterPill(label: 'Европа', active: _locFilter == 3, onTap: () => setState(() => _locFilter = 3)),
                    const SizedBox(width: 7),
                    _FilterPill(label: 'Обход РФ', active: _locFilter == 4, onTap: () => setState(() => _locFilter = 4)),
                  ],
                ),
              ),
              const SizedBox(height: 9),
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  style: OutlinedButton.styleFrom(
                    foregroundColor: _C.lime,
                    backgroundColor: _C.lime.withValues(alpha: 0.08),
                    side: BorderSide(color: _C.lime.withValues(alpha: 0.42)),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                    padding: const EdgeInsets.symmetric(vertical: 11),
                  ),
                  onPressed: () => _pickFastestServer(group, servers),
                  icon: const Icon(Icons.bolt_rounded, size: 18),
                  label: Text(
                    _testing ? 'Ищу самый быстрый узел…' : 'Выбрать самый быстрый сервер',
                    style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 13),
                  ),
                ),
              ),
              const SizedBox(height: 8),
            ],
          ),
        ),
        Expanded(
          child: filtered.isEmpty
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Text(
                      servers.isEmpty
                          ? 'Добавьте подписку на главном экране, чтобы увидеть серверы.'
                          : (_locFilter == 1
                              ? 'Нажмите на ★ рядом с сервером, чтобы закрепить его здесь.'
                              : 'По этому фильтру серверов не найдено.'),
                      textAlign: TextAlign.center,
                      style: const TextStyle(color: _C.muted, fontSize: 14, fontWeight: FontWeight.w600),
                    ),
                  ),
                )
              : ListView.builder(
                  physics: const BouncingScrollPhysics(),
                  padding: const EdgeInsets.fromLTRB(16, 2, 16, 122),
                  itemCount: filtered.length,
                  itemBuilder: (_, i) => _buildServerTile(filtered[i], group, isConnected, isBusy),
                ),
        ),
      ],
    );
  }

  Widget _buildServerTile(_ServerRow row, dynamic group, bool isConnected, bool isBusy) {
    final pingText = _fmtPing(row.pingMs, row.timedOut);
    final pColor = _pingColor(row.pingMs, row.timedOut);

    return Padding(
      padding: const EdgeInsets.only(bottom: 9),
      child: _SpecularGlass(
        radius: 18,
        accentBorder: row.selected,
        padding: EdgeInsets.zero,
        child: InkWell(
          borderRadius: BorderRadius.circular(18),
          onTap: () => _selectServer(row, group, isConnected, isBusy),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 11),
            child: Row(
              children: [
                Container(
                  width: 39,
                  height: 39,
                  alignment: Alignment.center,
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(12),
                    color: row.selected ? _C.lime.withValues(alpha: 0.14) : const Color(0x10FFFFFF),
                    border: Border.all(
                      color: row.selected ? _C.lime.withValues(alpha: 0.5) : _C.hairline,
                    ),
                  ),
                  child: Text(row.badge, style: const TextStyle(fontSize: 19)),
                ),
                const SizedBox(width: 11),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        row.cleanTitle,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          fontSize: 14,
                          fontWeight: row.selected ? FontWeight.w800 : FontWeight.w700,
                          color: _C.text,
                        ),
                      ),
                      const SizedBox(height: 2),
                      Text(
                        row.proto,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(fontSize: 10.5, color: _C.muted, fontWeight: FontWeight.w600),
                      ),
                    ],
                  ),
                ),
                GestureDetector(
                  onTap: () => _toggleFavorite(row.cleanTitle),
                  child: Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 4),
                    child: Icon(
                      row.isFavorite ? Icons.star_rounded : Icons.star_outline_rounded,
                      size: 19,
                      color: row.isFavorite ? _C.amber : _C.muted.withValues(alpha: 0.55),
                    ),
                  ),
                ),
                const SizedBox(width: 4),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.end,
                  children: [
                    _SignalBars(pingMs: row.pingMs, timedOut: row.timedOut),
                    const SizedBox(height: 3),
                    Text(
                      pingText,
                      style: TextStyle(
                        fontSize: 11.5,
                        fontWeight: FontWeight.w800,
                        color: pColor,
                        fontFeatures: const [ui.FontFeature.tabularFigures()],
                      ),
                    ),
                  ],
                ),
                if (row.selected) ...[
                  const SizedBox(width: 8),
                  Container(
                    width: 22,
                    height: 22,
                    decoration: const BoxDecoration(shape: BoxShape.circle, color: _C.lime),
                    child: const Icon(Icons.check_rounded, size: 15, color: _C.bg),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }

  // ==================== TAB 2: PRO LAB (SPEEDTEST + LEAK RADAR + DPI MATRIX) ====================
  Widget _buildLab(bool isConnected) {
    final verdict = _speedMbps >= 45
        ? '🎬 YouTube 4K 60fps HDR готов'
        : (_speedMbps >= 15 ? '✅ Full HD 1080p без буферизации' : (_speedMbps > 0 ? '⚡ Стабильный веб и мессенджеры' : 'Нажмите «Запустить тест»'));

    return ListView(
      physics: const BouncingScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 122),
      children: [
        const Text(
          'Диагностика и тесты',
          style: TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: _C.text, letterSpacing: -0.5),
        ),
        const SizedBox(height: 14),

        // 1. REAL BINARY STREAM SPEEDTEST GAUGE
        _SpecularGlass(
          radius: 24,
          accentBorder: _speedTesting || _speedMbps > 0,
          padding: const EdgeInsets.all(18),
          child: Column(
            children: [
              Row(
                children: [
                  const Icon(Icons.speed_rounded, color: _C.lime, size: 20),
                  const SizedBox(width: 8),
                  const Expanded(
                    child: Text(
                      'Честный спидтест тоннеля',
                      style: TextStyle(fontSize: 15.5, fontWeight: FontWeight.w900, color: _C.text),
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(99),
                      color: (isConnected ? _C.lime : _C.muted).withValues(alpha: 0.14),
                    ),
                    child: Text(
                      isConnected ? 'VPN ON' : 'ПРЯМОЙ',
                      style: TextStyle(
                        fontSize: 10.5,
                        fontWeight: FontWeight.w900,
                        color: isConnected ? _C.lime : _C.muted,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 14),
              SizedBox(
                width: 196,
                height: 142,
                child: Stack(
                  alignment: Alignment.center,
                  children: [
                    CustomPaint(
                      size: const Size(196, 142),
                      painter: _SpeedGaugePainter(
                        ratio: (_speedMbps / 150.0).clamp(0.0, 1.0).toDouble(),
                        progress: _speedProgress,
                        testing: _speedTesting,
                      ),
                    ),
                    Positioned(
                      bottom: 18,
                      child: Column(
                        children: [
                          Text(
                            _speedMbps > 0 ? _speedMbps.toStringAsFixed(1) : '0.0',
                            style: const TextStyle(
                              fontSize: 34,
                              fontWeight: FontWeight.w900,
                              color: _C.text,
                              letterSpacing: -1.0,
                              fontFeatures: [ui.FontFeature.tabularFigures()],
                            ),
                          ),
                          const Text(
                            'Мбит/с',
                            style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: _C.lime),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              Text(
                verdict,
                style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w700, color: _C.muted),
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: _StatBox(
                      title: 'Пинг',
                      value: _speedLatencyMs > 0 ? '$_speedLatencyMs ms' : '—',
                      accent: false,
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: _StatBox(
                      title: 'Джиттер',
                      value: _speedJitterMs > 0 ? '$_speedJitterMs ms' : '—',
                      accent: false,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 14),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton.icon(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: _C.lime,
                    foregroundColor: _C.bg,
                    elevation: 0,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                    padding: const EdgeInsets.symmetric(vertical: 13),
                  ),
                  onPressed: _speedTesting ? null : _runRealSpeedtest,
                  icon: Icon(_speedTesting ? Icons.hourglass_top_rounded : Icons.play_arrow_rounded, size: 20),
                  label: Text(
                    _speedTesting ? 'Измеряю канал…' : 'Запустить спидтест',
                    style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 14),
                  ),
                ),
              ),
            ],
          ),
        ),

        const SizedBox(height: 14),

        // 2. LIVE IP & DNS LEAK RADAR
        _SpecularGlass(
          radius: 22,
          accentBorder: _leakInfo?.isProtected == true,
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(
                    Icons.radar_rounded,
                    color: _leakInfo?.isProtected == true ? _C.emerald : _C.cyan,
                    size: 20,
                  ),
                  const SizedBox(width: 8),
                  const Expanded(
                    child: Text(
                      'Радар IP и утечек DNS',
                      style: TextStyle(fontSize: 15.5, fontWeight: FontWeight.w900, color: _C.text),
                    ),
                  ),
                  OutlinedButton(
                    style: OutlinedButton.styleFrom(
                      foregroundColor: _C.lime,
                      side: BorderSide(color: _C.lime.withValues(alpha: 0.45)),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(11)),
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                      minimumSize: Size.zero,
                    ),
                    onPressed: () => _checkLeakTelemetry(silent: false),
                    child: Text(
                      _checkingLeak ? '…' : 'Проверить',
                      style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 12),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              if (_leakInfo == null)
                const Text(
                  'Нажмите «Проверить», чтобы увидеть ваш текущий внешний IP, узел выхода и уровень шифрования TLS.',
                  style: TextStyle(fontSize: 12.5, color: _C.muted, height: 1.4),
                )
              else ...[
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(11),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(14),
                    color: (_leakInfo!.isProtected ? _C.emerald : _C.danger).withValues(alpha: 0.12),
                    border: Border.all(
                      color: (_leakInfo!.isProtected ? _C.emerald : _C.danger).withValues(alpha: 0.4),
                    ),
                  ),
                  child: Text(
                    _leakInfo!.isProtected
                        ? '🛡 Защита 100%: трафик идёт через зарубежный узел (${_leakInfo!.country})'
                        : '⚠️ Внимание: виден прямой IP провайдера (${_leakInfo!.country})',
                    style: TextStyle(
                      fontSize: 12.5,
                      fontWeight: FontWeight.w800,
                      color: _leakInfo!.isProtected ? _C.emerald : _C.danger,
                    ),
                  ),
                ),
                const SizedBox(height: 10),
                Row(
                  children: [
                    Expanded(child: _StatBox(title: 'Внешний IP', value: _leakInfo!.ip, accent: true)),
                    const SizedBox(width: 8),
                    Expanded(child: _StatBox(title: 'Узел / TLS', value: '${_leakInfo!.colo} · ${_leakInfo!.tlsVersion}', accent: false)),
                  ],
                ),
              ],
            ],
          ),
        ),

        const SizedBox(height: 14),

        // 3. LIVE TSPU / DPI BYPASS MATRIX
        _SpecularGlass(
          radius: 22,
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const Icon(Icons.shield_rounded, color: _C.emerald, size: 20),
                  const SizedBox(width: 8),
                  const Expanded(
                    child: Text(
                      'Матрица обхода ТСПУ РФ',
                      style: TextStyle(fontSize: 15.5, fontWeight: FontWeight.w900, color: _C.text),
                    ),
                  ),
                  GestureDetector(
                    onTap: _loadDpiMatrix,
                    child: const Icon(Icons.refresh_rounded, color: _C.muted, size: 19),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              if (_dpiProtos.isEmpty)
                const Text(
                  'VLESS Reality (XTLS :443) — 99% пробиваемость ТСПУ на мобильных и домашних сетях РФ.',
                  style: TextStyle(fontSize: 12.5, color: _C.muted, height: 1.4),
                )
              else ...[
                ..._dpiProtos.map((p) => Padding(
                      padding: const EdgeInsets.only(bottom: 9),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Expanded(
                                child: Text(
                                  p.name,
                                  style: TextStyle(
                                    fontSize: 13,
                                    fontWeight: p.ourStack ? FontWeight.w900 : FontWeight.w600,
                                    color: p.ourStack ? _C.lime : _C.text,
                                  ),
                                ),
                              ),
                              Text(
                                '${p.speedPct}%',
                                style: TextStyle(
                                  fontSize: 12,
                                  fontWeight: FontWeight.w800,
                                  color: p.ourStack ? _C.lime : _C.muted,
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 4),
                          ClipRRect(
                            borderRadius: BorderRadius.circular(99),
                            child: LinearProgressIndicator(
                              value: (p.speedPct / 100.0).clamp(0.05, 1.0).toDouble(),
                              minHeight: 5,
                              backgroundColor: const Color(0x18FFFFFF),
                              valueColor: AlwaysStoppedAnimation<Color>(
                                p.ourStack ? _C.lime : (p.speedPct > 30 ? _C.amber : _C.danger),
                              ),
                            ),
                          ),
                        ],
                      ),
                    )),
                if (_dpiRegions.isNotEmpty) ...[
                  const Divider(height: 18, color: _C.hairline),
                  const Text(
                    'ЗАДЕРЖКИ ПО РЕГИОНАМ РФ',
                    style: TextStyle(fontSize: 10.5, fontWeight: FontWeight.w800, letterSpacing: 0.8, color: _C.muted),
                  ),
                  const SizedBox(height: 8),
                  ..._dpiRegions.take(4).map((r) => Padding(
                        padding: const EdgeInsets.only(bottom: 6),
                        child: Row(
                          children: [
                            Expanded(
                              child: Text(r.region, style: const TextStyle(fontSize: 12, color: _C.text, fontWeight: FontWeight.w600)),
                            ),
                            Text('🇫🇮 ${r.fiPing}', style: const TextStyle(fontSize: 11.5, color: _C.lime, fontWeight: FontWeight.w700)),
                            const SizedBox(width: 8),
                            Text('🇩🇪 ${r.dePing}', style: const TextStyle(fontSize: 11.5, color: _C.cyan, fontWeight: FontWeight.w700)),
                          ],
                        ),
                      )),
                ],
              ],
            ],
          ),
        ),
      ],
    );
  }

  // ==================== TAB 3: LIVE AI SUPPORT ====================
  Widget _buildSupport(RemoteProfileEntity? remote, dynamic group, List<_ServerRow> servers) {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 8),
          child: Column(
            children: [
              Row(
                children: [
                  const Expanded(
                    child: Text(
                      'Помощь 24/7',
                      style: TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: _C.text, letterSpacing: -0.5),
                    ),
                  ),
                  TextButton.icon(
                    style: TextButton.styleFrom(
                      foregroundColor: _C.cyan,
                      backgroundColor: _C.cyan.withValues(alpha: 0.12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                    ),
                    onPressed: () => _openUrl(_supportUrl),
                    icon: const Icon(Icons.headset_mic_rounded, size: 16),
                    label: const Text('Оператор', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 12.5)),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              _SpecularGlass(
                radius: 18,
                accentBorder: true,
                padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 10),
                child: Row(
                  children: [
                    Container(
                      width: 36,
                      height: 36,
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(11),
                        color: _C.lime.withValues(alpha: 0.16),
                      ),
                      child: const Icon(Icons.auto_fix_high_rounded, color: _C.lime, size: 19),
                    ),
                    const SizedBox(width: 10),
                    const Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Починить в 1 тап',
                            style: TextStyle(fontSize: 13.5, fontWeight: FontWeight.w800, color: _C.text),
                          ),
                          Text(
                            'Обновит ключи и выберет быстрый узел',
                            style: TextStyle(fontSize: 11, color: _C.muted),
                          ),
                        ],
                      ),
                    ),
                    ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: _C.lime,
                        foregroundColor: _C.bg,
                        elevation: 0,
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(11)),
                        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
                        minimumSize: Size.zero,
                      ),
                      onPressed: () => _runAutoFix(remote, group, servers),
                      child: Text(
                        _autoFixing ? '…' : 'Старт',
                        style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 12),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 8),
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                physics: const BouncingScrollPhysics(),
                child: Row(
                  children: [
                    _QuickChip(text: 'Не грузит YouTube', onTap: () => _sendSupportMessage('Не грузит YouTube')),
                    const SizedBox(width: 6),
                    _QuickChip(text: 'Медленная скорость', onTap: () => _sendSupportMessage('Медленная скорость')),
                    const SizedBox(width: 6),
                    _QuickChip(text: 'Обход глушилок', onTap: () => _sendSupportMessage('Как обойти глушилки')),
                  ],
                ),
              ),
            ],
          ),
        ),
        Expanded(
          child: ListView.builder(
            controller: _chatScroll,
            physics: const BouncingScrollPhysics(),
            padding: const EdgeInsets.fromLTRB(16, 4, 16, 10),
            itemCount: _chat.length + (_sendingChat ? 1 : 0),
            itemBuilder: (_, i) {
              if (_sendingChat && i == _chat.length) {
                return const Align(
                  alignment: Alignment.centerLeft,
                  child: Padding(
                    padding: EdgeInsets.symmetric(vertical: 6),
                    child: Text('ИИ печатает…', style: TextStyle(color: _C.muted, fontSize: 12.5)),
                  ),
                );
              }
              final m = _chat[i];
              return Align(
                alignment: m.isUser ? Alignment.centerRight : Alignment.centerLeft,
                child: Container(
                  margin: const EdgeInsets.only(bottom: 9),
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 11),
                  constraints: const BoxConstraints(maxWidth: 300),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(18),
                    color: m.isUser ? _C.lime.withValues(alpha: 0.16) : const Color(0xCC131A29),
                    border: Border.all(
                      color: m.isUser ? _C.lime.withValues(alpha: 0.45) : _C.hairline,
                    ),
                  ),
                  child: Text(
                    m.text,
                    style: const TextStyle(color: _C.text, fontSize: 13.5, height: 1.4),
                  ),
                ),
              );
            },
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 4, 16, 110),
          child: _SpecularGlass(
            radius: 18,
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _chatCtrl,
                    onSubmitted: _sendSupportMessage,
                    style: const TextStyle(color: _C.text, fontSize: 14),
                    decoration: const InputDecoration(
                      hintText: 'Опишите проблему…',
                      hintStyle: TextStyle(color: _C.muted, fontSize: 13.5),
                      border: InputBorder.none,
                      isDense: true,
                      contentPadding: EdgeInsets.symmetric(vertical: 10),
                    ),
                  ),
                ),
                IconButton(
                  onPressed: () => _sendSupportMessage(_chatCtrl.text),
                  icon: const Icon(Icons.send_rounded, color: _C.lime, size: 20),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  // ==================== TAB 4: PROFILE, TARIFF & SETTINGS ====================
  Widget _buildProfile(dynamic profile, RemoteProfileEntity? remote) {
    final subInfo = remote?.subInfo;
    final unlimited = subInfo == null ? false : _isUnlimited(subInfo.total);

    return ListView(
      physics: const BouncingScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 122),
      children: [
        const Text(
          'Профиль и опции',
          style: TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: _C.text, letterSpacing: -0.5),
        ),
        const SizedBox(height: 14),

        // Tariff Hero Card
        _SpecularGlass(
          radius: 24,
          accentBorder: profile != null,
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(14),
                      color: _C.lime.withValues(alpha: 0.14),
                      border: Border.all(color: _C.lime.withValues(alpha: 0.45)),
                    ),
                    child: const Icon(Icons.diamond_rounded, color: _C.lime, size: 21),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          profile?.name ?? 'Нет активной подписки',
                          style: const TextStyle(fontSize: 16.5, fontWeight: FontWeight.w900, color: _C.text),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          subInfo != null ? 'Действует до ${_fmtDate(subInfo.expire)}' : 'Подключите ключ в боте',
                          style: const TextStyle(fontSize: 12, color: _C.muted, fontWeight: FontWeight.w600),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              if (subInfo != null) ...[
                const SizedBox(height: 14),
                Row(
                  children: [
                    Expanded(
                      child: _StatBox(
                        title: 'Лимит',
                        value: unlimited ? '♾ Безлимит' : _fmtBytes(subInfo.total),
                        accent: true,
                      ),
                    ),
                    const SizedBox(width: 9),
                    Expanded(
                      child: _StatBox(
                        title: 'Потрачено',
                        value: _fmtBytes(subInfo.consumption),
                        accent: false,
                      ),
                    ),
                  ],
                ),
              ],
              const SizedBox(height: 14),
              Row(
                children: [
                  Expanded(
                    child: ElevatedButton.icon(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: _C.lime,
                        foregroundColor: _C.bg,
                        elevation: 0,
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                        padding: const EdgeInsets.symmetric(vertical: 12),
                      ),
                      onPressed: () => _openUrl(_botUrl),
                      icon: const Icon(Icons.rocket_launch_rounded, size: 17),
                      label: const Text('Продлить', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 13.5)),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: OutlinedButton.icon(
                      style: OutlinedButton.styleFrom(
                        foregroundColor: _C.text,
                        side: const BorderSide(color: _C.hairline),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                        padding: const EdgeInsets.symmetric(vertical: 12),
                      ),
                      onPressed: () {
                        _hapticLight();
                        Clipboard.setData(const ClipboardData(text: _botUrl));
                        _toast('Ссылка на @TheLastVpn_bot скопирована');
                      },
                      icon: const Icon(Icons.star_rounded, size: 17, color: _C.amber),
                      label: const Text('Друзьям', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 13.5)),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),

        const SizedBox(height: 14),

        // Persisted App Preferences
        _SpecularGlass(
          radius: 22,
          padding: const EdgeInsets.symmetric(vertical: 6),
          child: Column(
            children: [
              _SwitchRow(
                icon: Icons.play_circle_outline_rounded,
                color: _C.lime,
                title: 'Автоподключение',
                subtitle: 'Включать VPN при запуске приложения',
                value: _autoConnectOnStart,
                onChanged: (v) {
                  _hapticLight();
                  setState(() => _autoConnectOnStart = v);
                  _setPrefBool(_kPrefAutoConnect, v);
                },
              ),
              const Divider(height: 1, color: _C.hairline, indent: 56),
              _SwitchRow(
                icon: Icons.visibility_off_rounded,
                color: _C.amber,
                title: 'Скрывать недоступные',
                subtitle: 'Убирать серверы без ответа после пинга',
                value: _hideDeadServers,
                onChanged: (v) {
                  _hapticLight();
                  setState(() => _hideDeadServers = v);
                  _setPrefBool(_kPrefHideDead, v);
                },
              ),
              const Divider(height: 1, color: _C.hairline, indent: 56),
              _SwitchRow(
                icon: Icons.vibration_rounded,
                color: _C.cyan,
                title: 'Тактильный отклик',
                subtitle: 'Лёгкая вибрация при нажатиях',
                value: _hapticsEnabled,
                onChanged: (v) {
                  setState(() => _hapticsEnabled = v);
                  _setPrefBool(_kPrefHaptics, v);
                  if (v) HapticFeedback.selectionClick();
                },
              ),
            ],
          ),
        ),

        const SizedBox(height: 14),

        // Core & External Links
        _SpecularGlass(
          radius: 22,
          padding: const EdgeInsets.symmetric(vertical: 6),
          child: Column(
            children: [
              _SettingsRow(
                icon: Icons.settings_ethernet_rounded,
                color: _C.emerald,
                title: 'Настройки ядра и маршрутизации',
                subtitle: 'TUN, Split Tunneling, DNS, обход РФ-сайтов',
                onTap: () {
                  _hapticLight();
                  widget.navigationShell.goBranch(1);
                  setState(() => _coreSettingsOpen = true);
                },
              ),
              const Divider(height: 1, color: _C.hairline, indent: 56),
              _SettingsRow(
                icon: Icons.add_link_rounded,
                color: _C.lime,
                title: profile != null ? 'Добавить или сменить подписку' : 'Добавить подписку',
                subtitle: 'Импорт ссылки или QR-код',
                onTap: _openAddSubSheet,
              ),
              const Divider(height: 1, color: _C.hairline, indent: 56),
              _SettingsRow(
                icon: Icons.wifi_tethering_rounded,
                color: _C.cyan,
                title: 'Статус серверов 24/7',
                subtitle: 'Живой мониторинг узлов и канал @THE_LAST_VPN_OFFICIAL',
                onTap: () => _openUrl(_statusUrl),
              ),
              const Divider(height: 1, color: _C.hairline, indent: 56),
              _SettingsRow(
                icon: Icons.open_in_new_rounded,
                color: _C.muted,
                title: 'Официальный канал Telegram',
                subtitle: 'Обновления, релизы и новости The Last VPN',
                onTap: () => _openUrl(_channelUrl),
              ),
            ],
          ),
        ),
        const SizedBox(height: 20),
        const Center(
          child: Text(
            'The Last VPN · v6.0 Pro Liquid Glass',
            style: TextStyle(fontSize: 12, color: _C.muted, fontWeight: FontWeight.w600),
          ),
        ),
      ],
    );
  }
}

// ==================== PRO LIQUID GLASS DESIGN SYSTEM ====================

class _VolumetricAuroraPainter extends CustomPainter {
  final double phase;
  final bool connected;
  final bool busy;
  const _VolumetricAuroraPainter({required this.phase, required this.connected, required this.busy});

  @override
  void paint(Canvas canvas, Size size) {
    final rect = Offset.zero & size;
    canvas.drawRect(rect, Paint()..color = _C.bg);

    final a = phase * 2 * pi;
    final dx = sin(a) * size.width * 0.09;
    final dy = cos(a) * size.height * 0.04;

    final topGlow = connected
        ? _C.lime.withValues(alpha: 0.16)
        : (busy ? _C.amber.withValues(alpha: 0.14) : const Color(0xFF1D325A).withValues(alpha: 0.30));

    final midGlow = connected
        ? _C.emerald.withValues(alpha: 0.13)
        : const Color(0xFF0E1D3B).withValues(alpha: 0.25);

    final c1 = Offset(size.width * 0.5 + dx * 0.45, size.height * 0.24 + dy * 0.4);
    canvas.drawCircle(
      c1,
      size.width * 0.78,
      Paint()..shader = ui.Gradient.radial(c1, size.width * 0.78, [topGlow, Colors.transparent]),
    );

    final c2 = Offset(size.width * 0.16 - dx * 0.7, size.height * 0.78 - dy);
    canvas.drawCircle(
      c2,
      size.width * 0.7,
      Paint()..shader = ui.Gradient.radial(c2, size.width * 0.7, [midGlow, Colors.transparent]),
    );

    for (int i = 0; i < 3; i++) {
      final path = Path();
      final baseY = size.height * (0.24 + i * 0.24);
      path.moveTo(-24, baseY);
      path.cubicTo(
        size.width * 0.32,
        baseY - 52 + sin(a + i * 1.1) * 22,
        size.width * 0.68,
        baseY + 52 + cos(a + i * 1.1) * 22,
        size.width + 24,
        baseY - 14,
      );
      canvas.drawPath(
        path,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.1
          ..color = (connected ? _C.lime : const Color(0xFF94A3B8)).withValues(alpha: 0.065),
      );
    }
  }

  @override
  bool shouldRepaint(covariant _VolumetricAuroraPainter old) =>
      old.phase != phase || old.connected != connected || old.busy != busy;
}

class _SpecularBorderPainter extends CustomPainter {
  final double radius;
  final bool accent;
  const _SpecularBorderPainter({required this.radius, required this.accent});

  @override
  void paint(Canvas canvas, Size size) {
    final rect = Offset.zero & size;
    final rrect = RRect.fromRectAndRadius(rect.deflate(0.6), Radius.circular(radius));
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = accent ? 1.25 : 1.0
      ..shader = ui.Gradient.linear(
        Offset.zero,
        Offset(size.width, size.height),
        accent
            ? [
                _C.lime.withValues(alpha: 0.72),
                _C.emerald.withValues(alpha: 0.28),
                Colors.white.withValues(alpha: 0.12),
              ]
            : [
                Colors.white.withValues(alpha: 0.30),
                Colors.white.withValues(alpha: 0.09),
                Colors.white.withValues(alpha: 0.04),
              ],
        const [0.0, 0.45, 1.0],
      );
    canvas.drawRRect(rrect, paint);
  }

  @override
  bool shouldRepaint(covariant _SpecularBorderPainter old) => old.radius != radius || old.accent != accent;
}

class _SpecularGlass extends StatelessWidget {
  final Widget child;
  final double radius;
  final EdgeInsetsGeometry padding;
  final bool accentBorder;
  const _SpecularGlass({
    required this.child,
    this.radius = 20,
    this.padding = const EdgeInsets.all(14),
    this.accentBorder = false,
  });

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(radius),
      child: BackdropFilter(
        filter: ui.ImageFilter.blur(sigmaX: 24, sigmaY: 24),
        child: CustomPaint(
          foregroundPainter: _SpecularBorderPainter(radius: radius, accent: accentBorder),
          child: Container(
            padding: padding,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(radius),
              gradient: const LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [_C.glassTop, _C.glassBot],
              ),
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withValues(alpha: 0.36),
                  blurRadius: 20,
                  offset: const Offset(0, 10),
                ),
              ],
            ),
            child: child,
          ),
        ),
      ),
    );
  }
}

class _SpeedGaugePainter extends CustomPainter {
  final double ratio;
  final double progress;
  final bool testing;
  const _SpeedGaugePainter({required this.ratio, required this.progress, required this.testing});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height * 0.66);
    final radius = size.width * 0.43;
    const startAngle = pi * 0.82;
    const sweepMax = pi * 1.36;

    // Background track
    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      startAngle,
      sweepMax,
      false,
      Paint()
        ..color = const Color(0x1EFFFFFF)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 10
        ..strokeCap = StrokeCap.round,
    );

    // Active speed sweep
    final activeSweep = sweepMax * (testing ? max(ratio, progress * 0.35) : ratio);
    if (activeSweep > 0.01) {
      canvas.drawArc(
        Rect.fromCircle(center: center, radius: radius),
        startAngle,
        activeSweep,
        false,
        Paint()
          ..shader = ui.Gradient.linear(
            Offset(0, size.height),
            Offset(size.width, 0),
            [_C.emerald, _C.lime],
          )
          ..style = PaintingStyle.stroke
          ..strokeWidth = 10
          ..strokeCap = StrokeCap.round,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _SpeedGaugePainter old) =>
      old.ratio != ratio || old.progress != progress || old.testing != testing;
}

class _VolumetricPowerSphere extends StatefulWidget {
  final bool connected;
  final bool busy;
  final bool error;
  final VoidCallback onTap;
  const _VolumetricPowerSphere({
    required this.connected,
    required this.busy,
    required this.error,
    required this.onTap,
  });

  @override
  State<_VolumetricPowerSphere> createState() => _VolumetricPowerSphereState();
}

class _VolumetricPowerSphereState extends State<_VolumetricPowerSphere> with SingleTickerProviderStateMixin {
  late final AnimationController _ctrl;
  bool _pressed = false;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(vsync: this, duration: const Duration(milliseconds: 2600))..repeat();
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final accent = widget.connected
        ? _C.lime
        : (widget.busy ? _C.amber : (widget.error ? _C.danger : const Color(0xFF94A3B8)));

    return GestureDetector(
      onTapDown: (_) => setState(() => _pressed = true),
      onTapCancel: () => setState(() => _pressed = false),
      onTapUp: (_) {
        setState(() => _pressed = false);
        widget.onTap();
      },
      child: AnimatedScale(
        scale: _pressed ? 0.92 : 1.0,
        duration: const Duration(milliseconds: 140),
        curve: Curves.easeOutCubic,
        child: SizedBox(
          width: 224,
          height: 224,
          child: AnimatedBuilder(
            animation: _ctrl,
            builder: (_, __) {
              final pulse = 0.5 + 0.5 * sin(_ctrl.value * 2 * pi);
              return Stack(
                alignment: Alignment.center,
                children: [
                  Container(
                    width: 206,
                    height: 206,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      boxShadow: [
                        BoxShadow(
                          color: accent.withValues(alpha: widget.connected ? (0.20 + pulse * 0.16) : 0.08),
                          blurRadius: widget.connected ? 54 : 26,
                          spreadRadius: widget.connected ? 5 : 0,
                        ),
                      ],
                    ),
                  ),
                  CustomPaint(
                    size: const Size(224, 224),
                    painter: _RadarDialPainter(
                      progress: _ctrl.value,
                      connected: widget.connected,
                      busy: widget.busy,
                      accent: accent,
                    ),
                  ),
                  Container(
                    width: 148,
                    height: 148,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: RadialGradient(
                        center: const Alignment(-0.34, -0.40),
                        radius: 0.96,
                        colors: [
                          widget.connected ? _C.lime.withValues(alpha: 0.30) : const Color(0xFF2C3852),
                          const Color(0xFF101624),
                          const Color(0xFF06080E),
                        ],
                      ),
                      border: Border.all(
                        color: widget.connected ? _C.lime.withValues(alpha: 0.78) : const Color(0x3DFFFFFF),
                        width: 1.6,
                      ),
                      boxShadow: [
                        BoxShadow(
                          color: Colors.black.withValues(alpha: 0.60),
                          blurRadius: 24,
                          offset: const Offset(0, 12),
                        ),
                      ],
                    ),
                    child: Stack(
                      alignment: Alignment.center,
                      children: [
                        Positioned(
                          top: 10,
                          left: 24,
                          right: 24,
                          child: Container(
                            height: 46,
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(99),
                              gradient: LinearGradient(
                                begin: Alignment.topCenter,
                                end: Alignment.bottomCenter,
                                colors: [
                                  Colors.white.withValues(alpha: 0.26),
                                  Colors.white.withValues(alpha: 0.0),
                                ],
                              ),
                            ),
                          ),
                        ),
                        Container(
                          width: 114,
                          height: 114,
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(
                              color: widget.connected
                                  ? _C.lime.withValues(alpha: 0.25)
                                  : Colors.white.withValues(alpha: 0.06),
                            ),
                          ),
                        ),
                        Icon(
                          Icons.power_settings_new_rounded,
                          size: 56,
                          color: widget.connected
                              ? _C.lime
                              : (widget.busy ? _C.amber : const Color(0xFFE2E8F5)),
                        ),
                      ],
                    ),
                  ),
                ],
              );
            },
          ),
        ),
      ),
    );
  }
}

class _RadarDialPainter extends CustomPainter {
  final double progress;
  final bool connected;
  final bool busy;
  final Color accent;
  const _RadarDialPainter({
    required this.progress,
    required this.connected,
    required this.busy,
    required this.accent,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2 - 12;
    const segments = 60;
    const step = (2 * pi) / segments;
    const gap = step * 0.38;

    for (int i = 0; i < segments; i++) {
      final start = -pi / 2 + i * step;
      double alpha = 0.13;
      if (connected) {
        final wave = 0.5 + 0.5 * sin((progress * 2 * pi) - i * 0.21);
        alpha = 0.42 + 0.58 * wave;
      } else if (busy) {
        final head = (progress * segments) % segments;
        var dist = (head - i) % segments;
        if (dist < 0) dist += segments;
        alpha = dist < 16 ? (1.0 - dist / 16.0) : 0.13;
      }

      canvas.drawArc(
        Rect.fromCircle(center: center, radius: radius),
        start,
        step - gap,
        false,
        Paint()
          ..color = (connected || busy ? accent : Colors.white).withValues(alpha: alpha)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 3.0
          ..strokeCap = StrokeCap.round,
      );
    }

    if (busy) {
      final sweepStart = -pi / 2 + progress * 2 * pi;
      canvas.drawArc(
        Rect.fromCircle(center: center, radius: radius - 10),
        sweepStart,
        pi * 0.65,
        false,
        Paint()
          ..color = _C.amber.withValues(alpha: 0.75)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2.0
          ..strokeCap = StrokeCap.round,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _RadarDialPainter old) =>
      old.progress != progress || old.connected != connected || old.busy != busy || old.accent != accent;
}

class _LiveSpeedSparkline extends CustomPainter {
  final List<double> samples;
  const _LiveSpeedSparkline({required this.samples});

  @override
  void paint(Canvas canvas, Size size) {
    if (samples.length < 2) return;
    double maxVal = 1024 * 64;
    for (final v in samples) {
      if (v > maxVal) maxVal = v;
    }

    final pts = <Offset>[];
    final dx = size.width / (samples.length - 1);
    for (int i = 0; i < samples.length; i++) {
      final norm = (samples[i] / maxVal).clamp(0.0, 1.0).toDouble();
      final y = size.height - 4 - norm * (size.height - 8);
      pts.add(Offset(i * dx, y));
    }

    final linePath = Path()..moveTo(pts.first.dx, pts.first.dy);
    for (int i = 0; i < pts.length - 1; i++) {
      final midX = (pts[i].dx + pts[i + 1].dx) / 2;
      linePath.cubicTo(midX, pts[i].dy, midX, pts[i + 1].dy, pts[i + 1].dx, pts[i + 1].dy);
    }

    final fillPath = Path.from(linePath)
      ..lineTo(size.width, size.height)
      ..lineTo(0, size.height)
      ..close();

    canvas.drawPath(
      fillPath,
      Paint()
        ..shader = ui.Gradient.linear(
          Offset.zero,
          Offset(0, size.height),
          [_C.lime.withValues(alpha: 0.26), _C.emerald.withValues(alpha: 0.0)],
        ),
    );

    canvas.drawPath(
      linePath,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.0
        ..strokeCap = StrokeCap.round
        ..shader = ui.Gradient.linear(
          Offset.zero,
          Offset(size.width, 0),
          [_C.emerald, _C.lime],
        ),
    );
  }

  @override
  bool shouldRepaint(covariant _LiveSpeedSparkline old) => true;
}

class _ScenarioPill extends StatelessWidget {
  final String emoji;
  final String label;
  final bool active;
  final VoidCallback onTap;
  const _ScenarioPill({
    required this.emoji,
    required this.label,
    required this.active,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 180),
        padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 9),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(15),
          color: active ? _C.lime.withValues(alpha: 0.18) : const Color(0xCC111725),
          border: Border.all(
            color: active ? _C.lime.withValues(alpha: 0.7) : _C.hairline,
          ),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(emoji, style: const TextStyle(fontSize: 14)),
            const SizedBox(width: 6),
            Text(
              label,
              style: TextStyle(
                fontSize: 12.5,
                fontWeight: FontWeight.w800,
                color: active ? _C.lime : _C.text,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SignalBars extends StatelessWidget {
  final int pingMs;
  final bool timedOut;
  const _SignalBars({required this.pingMs, required this.timedOut});

  @override
  Widget build(BuildContext context) {
    int activeBars = 0;
    Color col = _C.muted;
    if (pingMs > 0 && pingMs < 130) {
      activeBars = 4;
      col = _C.lime;
    } else if (pingMs >= 130 && pingMs < 240) {
      activeBars = 3;
      col = _C.lime;
    } else if (pingMs >= 240 && pingMs < 520) {
      activeBars = 2;
      col = _C.amber;
    } else if (pingMs >= 520 && pingMs < 4500) {
      activeBars = 1;
      col = _C.danger;
    } else if (timedOut) {
      activeBars = 0;
      col = _C.danger;
    }

    return Row(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.end,
      children: List.generate(4, (i) {
        final on = i < activeBars;
        return Container(
          width: 3,
          height: 5.0 + i * 3.0,
          margin: const EdgeInsets.only(left: 2),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(2),
            color: on ? col : const Color(0x28FFFFFF),
          ),
        );
      }),
    );
  }
}

class _TelemetryPill extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String label;
  const _TelemetryPill({required this.icon, required this.color, required this.label});

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 15, color: color),
        const SizedBox(width: 4),
        Text(
          label,
          style: const TextStyle(
            fontSize: 12.5,
            fontWeight: FontWeight.w800,
            color: _C.text,
            fontFeatures: [ui.FontFeature.tabularFigures()],
          ),
        ),
      ],
    );
  }
}

class _GlassCircleBtn extends StatelessWidget {
  final IconData icon;
  final VoidCallback onTap;
  final bool accent;
  final bool spinning;
  const _GlassCircleBtn({
    required this.icon,
    required this.onTap,
    this.accent = false,
    this.spinning = false,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: _SpecularGlass(
        radius: 14,
        accentBorder: accent,
        padding: EdgeInsets.zero,
        child: SizedBox(
          width: 38,
          height: 38,
          child: spinning
              ? const Padding(
                  padding: EdgeInsets.all(10),
                  child: CircularProgressIndicator(strokeWidth: 2, color: _C.lime),
                )
              : Icon(icon, size: 19, color: accent ? _C.lime : _C.text),
        ),
      ),
    );
  }
}

class _MiniGlassAction extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String label;
  final VoidCallback onTap;
  const _MiniGlassAction({
    required this.icon,
    required this.color,
    required this.label,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(13),
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 6),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(13),
          color: const Color(0x12FFFFFF),
          border: Border.all(color: _C.hairline),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, size: 15, color: color),
            const SizedBox(width: 5),
            Flexible(
              child: Text(
                label,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w800, color: _C.text),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _FilterPill extends StatelessWidget {
  final String label;
  final bool active;
  final VoidCallback onTap;
  const _FilterPill({required this.label, required this.active, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 180),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(99),
          color: active ? _C.lime : const Color(0x14FFFFFF),
          border: Border.all(color: active ? _C.lime : _C.hairline),
        ),
        child: Text(
          label,
          style: TextStyle(
            fontSize: 12.5,
            fontWeight: FontWeight.w800,
            color: active ? _C.bg : _C.text,
          ),
        ),
      ),
    );
  }
}

class _QuickChip extends StatelessWidget {
  final String text;
  final VoidCallback onTap;
  const _QuickChip({required this.text, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(99),
          color: const Color(0x14FFFFFF),
          border: Border.all(color: _C.hairline),
        ),
        child: Text(text, style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: _C.text)),
      ),
    );
  }
}

class _StatBox extends StatelessWidget {
  final String title;
  final String value;
  final bool accent;
  const _StatBox({required this.title, required this.value, required this.accent});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(11),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(14),
        color: const Color(0x0EFFFFFF),
        border: Border.all(color: accent ? _C.lime.withValues(alpha: 0.35) : _C.hairline),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(title, style: const TextStyle(fontSize: 10.5, color: _C.muted, fontWeight: FontWeight.w600)),
          const SizedBox(height: 3),
          Text(
            value,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.w900,
              color: accent ? _C.lime : _C.text,
            ),
          ),
        ],
      ),
    );
  }
}

class _SwitchRow extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String title;
  final String subtitle;
  final bool value;
  final ValueChanged<bool> onChanged;
  const _SwitchRow({
    required this.icon,
    required this.color,
    required this.title,
    required this.subtitle,
    required this.value,
    required this.onChanged,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
      child: Row(
        children: [
          Container(
            width: 36,
            height: 36,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(11),
              color: color.withValues(alpha: 0.14),
            ),
            child: Icon(icon, size: 19, color: color),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(title, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w800, color: _C.text)),
                Text(subtitle, style: const TextStyle(fontSize: 11.5, color: _C.muted)),
              ],
            ),
          ),
          GestureDetector(
            onTap: () => onChanged(!value),
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 200),
              curve: Curves.easeOutCubic,
              width: 48,
              height: 28,
              padding: const EdgeInsets.all(3),
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(99),
                color: value ? _C.lime : const Color(0x24FFFFFF),
                border: Border.all(
                  color: value ? _C.lime : _C.hairline,
                ),
              ),
              child: AnimatedAlign(
                duration: const Duration(milliseconds: 200),
                curve: Curves.easeOutCubic,
                alignment: value ? Alignment.centerRight : Alignment.centerLeft,
                child: Container(
                  width: 20,
                  height: 20,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: value ? _C.bg : _C.text,
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _SettingsRow extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String title;
  final String subtitle;
  final VoidCallback onTap;
  const _SettingsRow({
    required this.icon,
    required this.color,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
        child: Row(
          children: [
            Container(
              width: 36,
              height: 36,
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(11),
                color: color.withValues(alpha: 0.14),
              ),
              child: Icon(icon, size: 19, color: color),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(title, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w800, color: _C.text)),
                  Text(subtitle, style: const TextStyle(fontSize: 11.5, color: _C.muted)),
                ],
              ),
            ),
            const Icon(Icons.chevron_right_rounded, color: _C.muted, size: 20),
          ],
        ),
      ),
    );
  }
}

class _LiquidGlassDock extends StatefulWidget {
  final int index;
  final ValueChanged<int> onChanged;
  final List<String> labels;
  const _LiquidGlassDock({
    required this.index,
    required this.onChanged,
    required this.labels,
  });

  @override
  State<_LiquidGlassDock> createState() => _LiquidGlassDockState();
}

class _LiquidGlassDockState extends State<_LiquidGlassDock> with SingleTickerProviderStateMixin {
  late final AnimationController _slideCtrl;
  double _pos = 0;

  static const _icons = [
    Icons.shield_rounded,
    Icons.public_rounded,
    Icons.speed_rounded,
    Icons.support_agent_rounded,
    Icons.person_rounded,
  ];

  @override
  void initState() {
    super.initState();
    _pos = widget.index.toDouble();
    _slideCtrl = AnimationController.unbounded(vsync: this)
      ..addListener(() => setState(() => _pos = _slideCtrl.value));
  }

  @override
  void didUpdateWidget(covariant _LiquidGlassDock oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.index != widget.index) {
      final sim = SpringSimulation(
        const SpringDescription(mass: 1.0, stiffness: 380, damping: 28),
        _pos,
        widget.index.toDouble(),
        0,
      );
      _slideCtrl.animateWith(sim);
    }
  }

  @override
  void dispose() {
    _slideCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final bottomPad = MediaQuery.of(context).padding.bottom;
    return Padding(
      padding: EdgeInsets.fromLTRB(12, 0, 12, max(12.0, bottomPad + 6)),
      child: _SpecularGlass(
        radius: 30,
        padding: const EdgeInsets.all(5),
        child: SizedBox(
          height: 58,
          child: LayoutBuilder(
            builder: (context, constraints) {
              final count = widget.labels.length;
              final slotW = constraints.maxWidth / count;
              final pillLeft = _pos.clamp(0.0, (count - 1).toDouble()).toDouble() * slotW;
              return Stack(
                children: [
                  Positioned(
                    left: pillLeft,
                    top: 0,
                    bottom: 0,
                    width: slotW,
                    child: Container(
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(24),
                        gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          colors: [
                            _C.lime.withValues(alpha: 0.24),
                            _C.emerald.withValues(alpha: 0.08),
                          ],
                        ),
                        border: Border.all(color: _C.lime.withValues(alpha: 0.50), width: 1.0),
                      ),
                    ),
                  ),
                  Row(
                    children: List.generate(count, (i) {
                      final active = i == widget.index;
                      return Expanded(
                        child: GestureDetector(
                          behavior: HitTestBehavior.opaque,
                          onTap: () => widget.onChanged(i),
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(
                                _icons[i],
                                size: 21,
                                color: active ? _C.lime : _C.muted,
                              ),
                              const SizedBox(height: 3),
                              Text(
                                widget.labels[i],
                                maxLines: 1,
                                overflow: TextOverflow.fade,
                                softWrap: false,
                                style: TextStyle(
                                  fontSize: 10.5,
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
    );
  }
}
'''

ADAPTIVE_ICON_FG_XML = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#B4FF00"
        android:pathData="M59,24 L35,58 L52,58 L47,84 L73,49 L56,49 Z" />
</vector>
'''

ADAPTIVE_ICON_BG_XML = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#04060B"
        android:pathData="M0,0h108v108h-108z" />
</vector>
'''

ADAPTIVE_ICON_XML = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_thelast_bg" />
    <foreground android:drawable="@drawable/ic_launcher_thelast_fg" />
</adaptive-icon>
'''


def _png_chunk(tag, data):
    return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def _make_lightning_icon_png(size):
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        ny = y / float(size)
        for x in range(size):
            nx = x / float(size)
            dx = nx - 0.5
            dy = ny - 0.5
            dist = (dx * dx + dy * dy) ** 0.5
            r = int(4 + max(0.0, 0.44 - dist) * 24)
            g = int(6 + max(0.0, 0.44 - dist) * 64)
            b = int(11 + max(0.0, 0.44 - dist) * 30)
            a = 255
            in_top = (0.16 <= ny <= 0.54) and (0.58 - (ny - 0.16) * 0.78 <= nx <= 0.58 - (ny - 0.16) * 0.12)
            in_bot = (0.46 <= ny <= 0.84) and (0.42 + (0.84 - ny) * 0.12 <= nx <= 0.42 + (0.84 - ny) * 0.78)
            if in_top or in_bot:
                t = (ny - 0.16) / 0.68
                r = int(180 * (1 - t) + 0 * t)
                g = int(255 * (1 - t) + 229 * t)
                b = int(0 * (1 - t) + 153 * t)
            raw.extend((r, g, b, a))
    ihdr = struct.pack("!IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + _png_chunk(b"IEND", b"")


def patch_android_icons():
    sizes = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    res_dir = "android/app/src/main/res"
    if not os.path.isdir(res_dir):
        return
    for folder, sz in sizes.items():
        d = os.path.join(res_dir, folder)
        if not os.path.isdir(d):
            continue
        png_bytes = _make_lightning_icon_png(sz)
        for fname in glob.glob(os.path.join(d, "ic_launcher*.png")):
            with open(fname, "wb") as f:
                f.write(png_bytes)
        print(f"[OK]   Replaced PNG launcher icons in {folder} ({sz}px)")

    drawable_dir = os.path.join(res_dir, "drawable")
    anydpi_dir = os.path.join(res_dir, "mipmap-anydpi-v26")
    os.makedirs(drawable_dir, exist_ok=True)
    os.makedirs(anydpi_dir, exist_ok=True)
    with open(os.path.join(drawable_dir, "ic_launcher_thelast_fg.xml"), "w", encoding="utf-8") as f:
        f.write(ADAPTIVE_ICON_FG_XML)
    with open(os.path.join(drawable_dir, "ic_launcher_thelast_bg.xml"), "w", encoding="utf-8") as f:
        f.write(ADAPTIVE_ICON_BG_XML)
    for xml_name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        with open(os.path.join(anydpi_dir, xml_name), "w", encoding="utf-8") as f:
            f.write(ADAPTIVE_ICON_XML)
    print("[OK]   Installed native Android Adaptive VectorDrawable launcher icons")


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
    print("[OK]   Wrote lib/features/thelastvpn/thelast_vpn_shell.dart (v6 Pro)")


def patch_adaptive_layout(text):
    imp = "import 'package:hiddify/features/thelastvpn/thelast_vpn_shell.dart';"
    if imp not in text:
        text = imp + "\n" + text
    marker = "return PopScope("
    if "TheLastVpnShell(" not in text and marker in text:
        text = text.replace(marker, "return TheLastVpnShell(navigationShell: navigationShell);\n    // orig:\n    " + marker, 1)
    return text


def _scrub_json_obj(obj):
    if isinstance(obj, dict):
        return {k: _scrub_json_obj(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_scrub_json_obj(v) for v in obj]
    if isinstance(obj, str):
        return re.sub(r"Hiddify(\s+Next)?", APP_NAME, obj, flags=re.IGNORECASE)
    return obj


def _scrub_slang_dart(text):
    out_lines = []
    for line in text.splitlines(True):
        stripped = line.lstrip()
        if stripped.startswith(("import ", "export ", "part ", "library ")):
            out_lines.append(line)
            continue

        def _repl(m):
            s = m.group(0)
            if "package:" in s or "://" in s or ".dart" in s:
                return s
            return re.sub(r"(?<![A-Za-z0-9_])Hiddify(\s+Next)?(?![A-Za-z0-9_])", APP_NAME, s, flags=re.IGNORECASE)

        line = re.sub(r"'[^'\n]*Hiddify[^'\n]*'", _repl, line, flags=re.IGNORECASE)
        line = re.sub(r'"[^"\n]*Hiddify[^"\n]*"', _repl, line, flags=re.IGNORECASE)
        out_lines.append(line)
    return "".join(out_lines)


def patch_translations():
    for path in glob.glob("assets/translations/*.i18n.json"):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.loads("".join(f))
            cleaned = _scrub_json_obj(data)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(cleaned, f, ensure_ascii=False, indent=2)
        except Exception:
            patch_file(path, lambda t: re.sub(r"Hiddify(\s+Next)?", APP_NAME, t, flags=re.IGNORECASE), path)
    print("[OK]   Scrubbed assets/translations/*.i18n.json")

    count = 0
    for path in glob.glob("lib/gen/translations*.g.dart"):
        if patch_file(path, _scrub_slang_dart, f"Slang Dart ({path})"):
            count += 1
    print(f"[OK]   Scrubbed {count} compiled slang translation Dart files")


def patch_constants(text):
    text = re.sub(r'static const appName\s*=\s*"[^"]+";', f'static const appName = "{APP_NAME}";', text)
    text = re.sub(r"static const appName\s*=\s*'[^']+';", f"static const appName = '{APP_NAME}';", text)
    text = re.sub(r"https://" + r"t" + r"\.me/hiddify[^\"']*", CHANNEL_URL, text)
    text = re.sub(r"https://" + r"github" + r"\.com/hiddify/hiddify-app[^\"']*", BOT_URL, text)
    text = re.sub(r"https://" + r"hiddify" + r"\.com[^\"']*", WEB_URL, text)
    text = text.replace("Color(0xFF99AD7A)", "Color(0xFFB4FF00)")
    text = text.replace("Color(0xFF3282B8)", "Color(0xFF00E599)")
    return text


def patch_app_theme(text):
    text = text.replace("const Color(0xFF293CA0)", "const Color(0xFFB4FF00)")
    dark_scheme_old = (
        "darkColorScheme ?? ColorScheme.fromSeed(seedColor: const Color(0xFFB4FF00), brightness: Brightness.dark);"
    )
    dark_scheme_new = (
        "const ColorScheme.dark(\n"
        "      primary: Color(0xFFB4FF00),\n"
        "      onPrimary: Color(0xFF030508),\n"
        "      secondary: Color(0xFF00E599),\n"
        "      onSecondary: Color(0xFF030508),\n"
        "      tertiary: Color(0xFF38BDF8),\n"
        "      surface: Color(0xFF0A0E17),\n"
        "      onSurface: Color(0xFFF6F9FF),\n"
        "      error: Color(0xFFFF4D6D),\n"
        "    );"
    )
    text = text.replace(dark_scheme_old, dark_scheme_new)
    black_tok = "Colors." + "black"
    text = text.replace(
        f"scaffoldBackgroundColor: mode.trueBlack ? {black_tok} : scheme.surface,",
        f"scaffoldBackgroundColor: mode.trueBlack ? {black_tok} : const Color(0xFF030508),",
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


def patch_android_strings():
    for path in glob.glob("android/app/src/main/res/values*/strings.xml"):
        patch_file(path, lambda t: re.sub(r"Hiddify(\s+Next)?", APP_NAME, t, flags=re.IGNORECASE), f"Android strings ({path})")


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
    print("=== Applying The Last VPN Ultimate Pro Liquid Glass v6 Rebrand ===")
    write_shell()
    patch_file("lib/core/router/adaptive_layout/my_adaptive_layout.dart", patch_adaptive_layout, "Ultimate Pro Liquid Glass Shell")
    patch_translations()
    patch_file("lib/core/model/constants.dart", patch_constants, "Constants")
    for theme_path in glob.glob("lib/**/app_theme.dart", recursive=True):
        patch_file(theme_path, patch_app_theme, "Liquid Glass AppTheme")
    for gpath in ["android/app/build.gradle", "android/app/build.gradle.kts"]:
        patch_file(gpath, patch_android_gradle, "Android applicationId")
    patch_file("android/app/src/main/AndroidManifest.xml", patch_android_manifest, "Android Manifest")
    patch_android_strings()
    patch_android_icons()
    patch_windows_files()
    patch_logos()
    disable_sentry()
    print("=== v6 Pro Rebrand complete! ===")


if __name__ == "__main__":
    main()
