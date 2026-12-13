// Capture build of Baggo for the promo video (never shipped).
//
// The real app, local-only, plus a loopback control server that performs real
// pointer events inside the running app and logs where and when each one
// happened, so the touch effects in the video line up with what the app saw.
// `scripts/capture.py` drives it. Run through `scripts/run_app.sh`.
import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:shopping_list/app/app_dependencies.dart';
import 'package:shopping_list/core/theme/theme_provider.dart';
import 'package:shopping_list/data/services/app_supabase.dart';
import 'package:shopping_list/data/services/reminder_service.dart';
import 'package:shopping_list/domain/models/custom_collection.dart';
import 'package:shopping_list/domain/models/shopping_list.dart';
import 'package:shopping_list/domain/models/shopping_list_item.dart';
import 'package:shopping_list/main.dart' as app;

/// Two capture apps can run side by side (the Share take): each its own port.
const _port = int.fromEnvironment('BRIDGE_PORT', defaultValue: 8765);

/// Full-screen flash used to line the app's clock up with the screen recording.
final _marker = ValueNotifier<bool>(false);
final _log = <Map<String, Object>>[];
var _pointer = 1000;

/// The app's transparent title bars leave iOS drawing a white clock on the
/// light ground; the capture asks for dark status text while that is showing.
final _darkStatus = ValueNotifier<bool>(false);
final _clock = Stopwatch()..start();

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final prefs = await SharedPreferences.getInstance();
  // Local-only takes run in "offline mode"; the Share take is a real signed-in
  // account, and offline mode would hide its session from sync.
  const online = bool.fromEnvironment('CAPTURE_ONLINE');
  await prefs.setBool('baggo.auth.offline_mode', !online);
  await prefs.setBool('baggo.tutorial.offerAccepted', false);
  if (prefs.getInt('theme_mode') == null) {
    await prefs.setInt('theme_mode', ThemeMode.light.index);
  }
  unawaited(_serve());
  await app.runBaggo(wrapApp: (child) => _Marked(child: child));
}

class _Marked extends StatelessWidget {
  const _Marked({required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) => Stack(
    textDirection: TextDirection.ltr,
    children: [
      child,
      Positioned(
        left: 0,
        right: 0,
        top: 0,
        height: 40,
        child: ValueListenableBuilder<bool>(
          valueListenable: _darkStatus,
          builder: (_, on, _) => on
              ? const AnnotatedRegion<SystemUiOverlayStyle>(
                  value: SystemUiOverlayStyle.dark,
                  child: SizedBox.expand(),
                )
              : const SizedBox.shrink(),
        ),
      ),
      Positioned.fill(
        child: IgnorePointer(
          child: ValueListenableBuilder<bool>(
            valueListenable: _marker,
            builder: (_, on, _) => on
                ? const ColoredBox(color: Color(0xFFFF00FF))
                : const SizedBox.shrink(),
          ),
        ),
      ),
    ],
  );
}

int get _now => DateTime.now().millisecondsSinceEpoch;

Future<void> _serve() async {
  final server = await HttpServer.bind(InternetAddress.loopbackIPv4, _port);
  await for (final request in server) {
    final q = request.uri.queryParameters;
    double d(String key) => double.parse(q[key]!);
    int ms(String key, int fallback) => int.parse(q[key] ?? '$fallback');
    Object result = 'ok';
    try {
      switch (request.uri.path) {
        case '/dump':
          result = _dump();
        case '/tap':
          await _tap(Offset(d('x'), d('y')), ms('hold', 90));
        case '/drag':
          await _drag(
            Offset(d('x1'), d('y1')),
            Offset(d('x2'), d('y2')),
            ms('ms', 300),
            ms('hold', 0),
          );
        case '/type':
          await _type(q['text']!, ms('gap', 70));
        case '/mark':
          _marker.value = true;
          WidgetsBinding.instance.scheduleFrame();
          await WidgetsBinding.instance.endOfFrame;
          _log.add({'kind': 'mark', 't': _now});
          await Future<void>.delayed(const Duration(milliseconds: 150));
          _marker.value = false;
        case '/status':
          _darkStatus.value = q['dark'] == '1';
        case '/seed':
          result = await _seed(jsonDecode(q['data']!) as Map<String, dynamic>);
        case '/theme':
          final theme = ReminderService.navigatorKey.currentContext!
              .read<ThemeProvider>();
          if (q['scheme'] != null) {
            await theme.setColorScheme(BaggoColorScheme.fromName(q['scheme']));
          }
          if (q['mode'] != null) {
            await theme.setMode(ThemeMode.values.byName(q['mode']!));
          }
        case '/note':
          // A user's own note on a product (the Collect take), as the item
          // screen's note field would save it.
          final items =
              ReminderService.navigatorKey.currentContext!.itemRepository;
          final all = await items.getAllItems();
          final item = all.firstWhere((i) => i.name == q['item']);
          await items.updateItem(item.copyWith(note: q['text']));
        case '/signin':
          // Only the Share take is online (run_app_cloud.sh, dev project).
          await AppSupabase.client!.auth.signInWithPassword(
            email: q['email']!,
            password: q['password']!,
          );
        case '/sync':
          // One round now, instead of waiting for the app's own schedule.
          await ReminderService.navigatorKey.currentContext!.syncService!
              .sync();
        case '/syncstatus':
          final sync =
              ReminderService.navigatorKey.currentContext!.syncService!;
          result = '${sync.status.value.name} ${sync.lastError}';
        case '/whoami':
          result = AppSupabase.client?.auth.currentUser?.email ?? 'signed out';
        case '/clearrecent':
          final items =
              ReminderService.navigatorKey.currentContext!.itemRepository;
          for (final item in await items.getRecentItems()) {
            await items.removeRecentItem(item.id!);
          }
        case '/home':
          ReminderService.navigatorKey.currentState!.popUntil(
            (route) => route.isFirst,
          );
        case '/log':
          result = _log;
        case '/clear':
          _log.clear();
        default:
          result = 'unknown';
      }
    } catch (error) {
      request.response.statusCode = 500;
      result = '$error';
    }
    request.response.headers.contentType = ContentType.json;
    request.response.write(jsonEncode(result));
    await request.response.close();
  }
}

int get _viewId =>
    WidgetsBinding.instance.platformDispatcher.views.first.viewId;

void _send(PointerEvent event) =>
    GestureBinding.instance.handlePointerEvent(event);

Future<void> _tap(Offset at, int hold) async {
  final id = _pointer++;
  final start = _now;
  _send(
    PointerDownEvent(
      pointer: id,
      position: at,
      viewId: _viewId,
      timeStamp: _clock.elapsed,
    ),
  );
  await Future<void>.delayed(Duration(milliseconds: hold));
  _send(
    PointerUpEvent(
      pointer: id,
      position: at,
      viewId: _viewId,
      timeStamp: _clock.elapsed,
    ),
  );
  _log.add({
    'kind': hold > 400 ? 'long' : 'tap',
    't': start,
    'end': _now,
    'x': at.dx,
    'y': at.dy,
  });
}

Future<void> _drag(Offset from, Offset to, int ms, int hold) async {
  final id = _pointer++;
  final start = _now;
  final path = <List<num>>[];
  _send(
    PointerDownEvent(
      pointer: id,
      position: from,
      viewId: _viewId,
      timeStamp: _clock.elapsed,
    ),
  );
  var previous = from;
  final watch = Stopwatch()..start();
  var t = 0.0;
  while (t < 1) {
    await Future<void>.delayed(const Duration(milliseconds: 8));
    t = (watch.elapsedMilliseconds / ms).clamp(0.0, 1.0);
    final at = Offset.lerp(from, to, Curves.easeInOut.transform(t))!;
    _send(
      PointerMoveEvent(
        pointer: id,
        position: at,
        delta: at - previous,
        viewId: _viewId,
        timeStamp: _clock.elapsed,
      ),
    );
    path.add([_now, at.dx, at.dy]);
    previous = at;
  }
  if (hold > 0) await Future<void>.delayed(Duration(milliseconds: hold));
  _send(
    PointerUpEvent(
      pointer: id,
      position: to,
      viewId: _viewId,
      timeStamp: _clock.elapsed,
    ),
  );
  _log.add({
    'kind': 'drag',
    't': start,
    'end': _now,
    'x': from.dx,
    'y': from.dy,
    'path': path,
  });
}

/// Types into whichever field holds the focus, one character at a time.
Future<void> _type(String text, int gap) async {
  final context = FocusManager.instance.primaryFocus?.context;
  final field = context?.findAncestorStateOfType<EditableTextState>();
  if (field == null) throw StateError('no focused field');
  var value = '';
  for (final char in text.characters) {
    value += char;
    field.userUpdateTextEditingValue(
      TextEditingValue(
        text: value,
        selection: TextSelection.collapsed(offset: value.length),
      ),
      SelectionChangedCause.keyboard,
    );
    _log.add({'kind': 'key', 't': _now});
    await Future<void>.delayed(Duration(milliseconds: gap));
  }
}

/// Every text, icon and tooltip a finger could reach right now.
List<Map<String, Object>> _dump() {
  final out = <Map<String, Object>>[];
  void visit(Element element) {
    final widget = element.widget;
    String? label;
    if (widget is RichText) {
      label = widget.text.toPlainText();
    } else if (widget is EditableText) {
      label = 'field:${widget.controller.text}';
    } else if (widget is Tooltip) {
      label = 'tip:${widget.message}';
    }
    if (label != null) {
      final box = element.findRenderObject();
      if (box is RenderBox && box.hasSize && box.attached) {
        final rect = box.localToGlobal(Offset.zero) & box.size;
        final hits = HitTestResult();
        WidgetsBinding.instance.hitTestInView(hits, rect.center, _viewId);
        if (hits.path.any((entry) => entry.target == box)) {
          out.add({
            't': label.runes.length == 1 && label.runes.first > 0xE000
                ? 'icon:${label.runes.first.toRadixString(16)}'
                : label,
            'x': rect.center.dx.round(),
            'y': rect.center.dy.round(),
            'w': rect.width.round(),
            'h': rect.height.round(),
          });
        }
      }
    }
    element.visitChildren(visit);
  }

  WidgetsBinding.instance.rootElement?.visitChildren(visit);
  return out;
}

/// Demo data through the app's own repositories: favourites, collections and
/// lists. Items are named by their exact catalog name.
Future<String> _seed(Map<String, dynamic> data) async {
  final context = ReminderService.navigatorKey.currentContext!;
  final items = context.itemRepository;
  final lists = context.shoppingListRepository;
  final collections = context.collectionRepository;
  final all = {for (final item in await items.getAllItems()) item.name: item};
  if (data['wipe'] == true) {
    for (final list in await lists.getShoppingLists()) {
      await lists.deleteShoppingList(list.id!);
    }
    for (final collection in await collections.getCollections()) {
      await collections.deleteCollection(collection.id!);
    }
    // Favorites and Missing are flags on the items themselves: clear them too,
    // so a take starts from the same shelves whatever the last one did.
    for (final item in all.values) {
      if (item.pinned || item.missing) {
        await items.updateItem(item.copyWith(pinned: false, missing: false));
      }
    }
  }
  for (final name in (data['favorites'] as List? ?? [])) {
    await items.updateItem(all[name]!.copyWith(pinned: true));
  }
  for (final c in (data['collections'] as List? ?? [])) {
    await collections.insertCollection(
      CustomCollection(
        name: c['name'] as String,
        iconName: c['icon'] as String,
        itemIds: [for (final name in c['items'] as List) all[name]!.id!],
        createdAt: DateTime.now(),
      ),
    );
  }
  for (final l in (data['lists'] as List? ?? [])) {
    final id = await lists.insertShoppingList(
      ShoppingList(
        name: l['name'] as String,
        dateCreated: DateTime.now(),
        iconName: l['icon'] as String,
      ),
    );
    var index = 0;
    for (final name in l['items'] as List) {
      final item = all[name]!;
      await lists.insertShoppingListItem(
        ShoppingListItem(
          shoppingListId: id,
          itemId: item.id!,
          unitId: item.unitId,
          quantity: 1,
          checked: index++ < (l['checked'] as int? ?? 0),
        ),
      );
    }
  }
  return 'items: ${all.length}';
}
