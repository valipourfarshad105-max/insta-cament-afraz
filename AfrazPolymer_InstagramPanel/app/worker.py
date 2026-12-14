import json
import random
from urllib.parse import quote

from PyQt5.QtCore import QObject, QTimer, pyqtSignal

from .report import append_report_row, now_str


def build_search_url(search_text: str) -> str:
    text = (search_text or "").strip()
    if not text:
        return "https://www.instagram.com/explore/"
    if text.startswith("http://") or text.startswith("https://"):
        return text
    # hashtag
    if text.startswith("#"):
        tag = text.lstrip("#").strip()
        return "https://www.instagram.com/explore/tags/{}/".format(quote(tag))
    # If it looks like a single word/tag without spaces, treat as tag.
    # Otherwise use the keyword search page.
    if " " in text:
        return "https://www.instagram.com/explore/search/keyword/?q={}".format(quote(text))
    return "https://www.instagram.com/explore/tags/{}/".format(quote(text))


COLLECT_POSTS_JS = r"""
(function() {
  try {
    const anchors = Array.from(document.querySelectorAll('a[href]'));
    const hrefs = [];
    for (const a of anchors) {
      const href = a.href || '';
      if (href.indexOf('/p/') !== -1 || href.indexOf('/reel/') !== -1) {
        // normalize
        const u = href.split('?')[0];
        if (hrefs.indexOf(u) === -1) hrefs.push(u);
      }
    }
    return JSON.stringify({ok: true, links: hrefs, count: hrefs.length});
  } catch (e) {
    return JSON.stringify({ok: false, error: String(e), links: []});
  }
})()
"""

SCROLL_JS = r"""
(function() {
  window.scrollBy(0, Math.round(window.innerHeight * 0.9));
  return JSON.stringify({ok: true, y: window.scrollY});
})()
"""

DISMISS_POPUPS_JS = r"""
(function() {
  const texts = ['not now','بعداً','الان نه','فعلا نه','نه اکنون','not now'];
  const btns = Array.from(document.querySelectorAll('button, div[role="button"]'));
  let clicked = 0;
  for (const b of btns) {
    const t = (b.innerText || b.textContent || '').trim().toLowerCase();
    if (!t) continue;
    for (const needle of texts) {
      if (t === needle) { try { b.click(); clicked++; } catch(e) {} }
    }
  }
  return JSON.stringify({ok:true, clicked: clicked});
})()
"""


def make_prepare_comment_js(comment_text: str) -> str:
    payload = json.dumps(comment_text)
    return r"""
(function() {
  const COMMENT = __COMMENT__;
  function isVisible(el) {
    if (!el) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  }
  function findCommentBox() {
    // Prefer textarea with comment-related label
    const all = Array.from(document.querySelectorAll('textarea, [contenteditable="true"]'));
    const scored = [];
    for (const el of all) {
      if (!isVisible(el)) continue;
      const label = ((el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('placeholder') || '') + ' ' + (el.getAttribute('data-placeholder') || '')).toLowerCase();
      let score = 0;
      if (label.includes('comment')) score += 10;
      if (label.includes('نظر')) score += 10;
      if (label.includes('دیدگاه')) score += 10;
      if (label.includes('añadir')) score += 5;
      if (label.includes('ajouter')) score += 5;
      if (label.includes('add a comment')) score += 10;
      if (el.tagName === 'TEXTAREA') score += 2;
      // comment box is usually near bottom; prefer lower elements
      const r = el.getBoundingClientRect();
      score += Math.min(5, Math.floor(r.top / 200));
      scored.push({el, score});
    }
    scored.sort((a,b) => b.score - a.score);
    if (scored.length > 0 && scored[0].score > 0) return scored[0].el;
    // fallback: any visible textarea inside a form
    const formTa = Array.from(document.querySelectorAll('form textarea')).find(isVisible);
    if (formTa) return formTa;
    // fallback: any visible textarea
    const anyTa = Array.from(document.querySelectorAll('textarea')).find(isVisible);
    if (anyTa) return anyTa;
    // fallback: contenteditable
    const ce = Array.from(document.querySelectorAll('[contenteditable="true"]')).find(isVisible);
    return ce || null;
  }

  function setNativeValue(el, value) {
    const proto = el.tagName === 'TEXTAREA' ? window.HTMLTextAreaElement.prototype : window.HTMLInputElement.prototype;
    const desc = Object.getOwnPropertyDescriptor(proto, 'value');
    if (desc && desc.set) {
      desc.set.call(el, value);
    } else {
      el.value = value;
    }
    el.dispatchEvent(new Event('input', {bubbles: true}));
    el.dispatchEvent(new Event('change', {bubbles: true}));
    el.dispatchEvent(new InputEvent('input', {bubbles: true, data: value, inputType: 'insertText'}));
  }

  try {
    const box = findCommentBox();
    if (!box) return JSON.stringify({ok: false, error: 'COMMENT_BOX_NOT_FOUND'});
    box.scrollIntoView({block: 'center'});
    box.focus();
    box.click();

    if (box.tagName === 'TEXTAREA' || box.tagName === 'INPUT') {
      setNativeValue(box, COMMENT);
    } else {
      // contenteditable
      box.focus();
      document.execCommand('selectAll', false, null);
      document.execCommand('insertText', false, COMMENT);
      if (!box.textContent || box.textContent.trim() === '') {
        box.textContent = COMMENT;
        box.dispatchEvent(new InputEvent('input', {bubbles: true, data: COMMENT, inputType: 'insertText'}));
      }
    }

    // store reference for submit step
    window.__IG_DASH_LAST_BOX__ = box;
    return JSON.stringify({ok: true, tag: box.tagName.toLowerCase()});
  } catch (e) {
    return JSON.stringify({ok: false, error: String(e)});
  }
})()
""".replace("__COMMENT__", payload)


SUBMIT_COMMENT_JS = r"""
(function() {
  function isVisible(el) {
    if (!el) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  }
  function findCommentBox() {
    const box = window.__IG_DASH_LAST_BOX__;
    if (box && isVisible(box)) return box;
    const all = Array.from(document.querySelectorAll('textarea, [contenteditable="true"]')).filter(isVisible);
    return all.length ? all[all.length - 1] : null;
  }
  function findPostButton(textarea) {
    const form = textarea ? textarea.closest('form') : null;
    const root = form || document;

    // 1) Look for explicit Post/ارسال buttons
    const candidates = Array.from(root.querySelectorAll('button, div[role="button"], span[role="button"]'));
    const textsOk = ['post','ارسال','فرستادن','publicar','publier','posten','share','enviar'];
    for (const btn of candidates) {
      const txt = (btn.innerText || btn.textContent || '').trim().toLowerCase();
      if (!txt) continue;
      if (textsOk.indexOf(txt) !== -1) {
        const disabled = btn.disabled || btn.getAttribute('aria-disabled') === 'true' || btn.getAttribute('tabindex') === '-1';
        const style = window.getComputedStyle(btn);
        const faded = style && (parseFloat(style.opacity) < 0.5);
        if (!disabled && !faded && isVisible(btn)) return btn;
      }
    }

    // 2) form submit button
    if (form) {
      const submit = form.querySelector('button[type="submit"]');
      if (submit && !submit.disabled && isVisible(submit)) return submit;
      // any button in form that looks enabled
      const btns = Array.from(form.querySelectorAll('button, div[role="button"]'));
      for (const b of btns) {
        const txt = (b.innerText || '').trim();
        if (txt && txt.length < 20) {
          const disabled = b.disabled || b.getAttribute('aria-disabled') === 'true';
          if (!disabled && isVisible(b)) return b;
        }
      }
    }
    return null;
  }

  try {
    const box = findCommentBox();
    if (!box) return JSON.stringify({ok: false, error: 'COMMENT_BOX_NOT_FOUND'});

    // Re-dispatch input to make sure React picked it up
    const val = (box.value !== undefined) ? box.value : (box.textContent || '');
    if (!val || !val.trim()) {
      return JSON.stringify({ok: false, error: 'COMMENT_TEXT_EMPTY_AFTER_SET'});
    }

    const btn = findPostButton(box);
    if (btn) {
      btn.click();
      return JSON.stringify({ok: true, method: 'button'});
    }

    // Fallback: press Enter in form
    const form = box.closest('form');
    if (form) {
      // try requestSubmit
      if (typeof form.requestSubmit === 'function') {
        try { form.requestSubmit(); return JSON.stringify({ok: true, method: 'requestSubmit'}); } catch(e) {}
      }
      try { form.submit(); return JSON.stringify({ok: true, method: 'form_submit'}); } catch(e) {}
    }

    // Last resort: Enter key event
    box.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true}));
    box.dispatchEvent(new KeyboardEvent('keypress', {key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true}));
    box.dispatchEvent(new KeyboardEvent('keyup', {key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true}));
    return JSON.stringify({ok: true, method: 'enter_key', warning: 'POST_BUTTON_NOT_FOUND_TRIED_ENTER'});
  } catch (e) {
    return JSON.stringify({ok: false, error: String(e)});
  }
})()
"""


class AutomationWorker(QObject):
    log = pyqtSignal(str)
    status = pyqtSignal(str)
    report_row = pyqtSignal(dict)
    finished = pyqtSignal()
    progress = pyqtSignal(int, int)  # done, total

    def __init__(self, browser, parent=None):
        super().__init__(parent)
        self.browser = browser  # QWebEngineView
        self._running = False
        self._paused = False
        self._stop_requested = False
        self._config = {}
        self._post_links = []
        self._index = 0
        self._done_count = 0
        self._search_url = ""
        self._phase = "idle"  # idle, loading_search, collecting, commenting, waiting_interval
        self._collected_scrolls = 0
        self._max_scrolls = 10
        self._pending_load_callback = None
        self._current_post_url = ""

        # Hook loadFinished
        self.browser.loadFinished.connect(self._on_load_finished)

    def is_running(self):
        return self._running

    def start(self, config: dict):
        if self._running:
            self.log.emit("⚠️ برنامه در حال اجراست.")
            return
        self._config = dict(config)
        self._running = True
        self._paused = False
        self._stop_requested = False
        self._post_links = []
        self._index = 0
        self._done_count = 0
        self._collected_scrolls = 0
        self._search_url = build_search_url(self._config.get("search_text", ""))
        self._phase = "idle"

        delay = int(self._config.get("start_delay_seconds", 0) or 0)
        max_comments = int(self._config.get("max_comments", 20) or 20)
        interval = int(self._config.get("interval_seconds", 60) or 60)
        self.log.emit("▶️ شروع شد.")
        self.log.emit("🔎 متن جستجو: {}".format(self._config.get("search_text", "")))
        self.log.emit("💬 متن کامنت: {}".format(self._config.get("comment_text", "")))
        self.log.emit("⏱ فاصله بین کامنت‌ها: {} ثانیه | تعداد هدف: {}".format(interval, max_comments))
        if delay > 0:
            self.log.emit("⏳ شروع پس از {} ثانیه...".format(delay))
            self.status.emit("در انتظار شروع...")
            QTimer.singleShot(delay * 1000, self._begin_search)
        else:
            self._begin_search()

    def stop(self):
        if not self._running:
            return
        self._stop_requested = True
        self._paused = False
        self.log.emit("⏹ درخواست توقف ثبت شد...")
        self.status.emit("در حال توقف...")

    def pause(self):
        if not self._running:
            return
        self._paused = True
        self.log.emit("⏸ مکث شد.")
        self.status.emit("مکث")

    def resume(self):
        if not self._running:
            return
        if not self._paused:
            return
        self._paused = False
        self.log.emit("▶️ ادامه از سر گرفته شد.")
        self.status.emit("در حال اجرا...")
        # Resume based on phase
        if self._phase == "waiting_interval":
            self._schedule_next_comment()
        elif self._phase == "collecting":
            self._collect_posts()
        elif self._phase == "commenting":
            self._open_next_post()
        else:
            self._open_next_post()

    def _finish(self, reason="پایان"):
        if not self._running:
            return
        self._running = False
        self._paused = False
        self._phase = "idle"
        self.status.emit("متوقف شد")
        self.log.emit("✅ پایان اجرا: {}".format(reason))
        self.finished.emit()

    def _begin_search(self):
        if self._stop_requested:
            self._finish("توسط کاربر متوقف شد")
            return
        if self._paused:
            QTimer.singleShot(1000, self._begin_search)
            return
        self._phase = "loading_search"
        self.status.emit("در حال باز کردن صفحه جستجو...")
        self.log.emit("🌐 باز کردن: {}".format(self._search_url))
        self._set_pending_load_callback(self._after_search_load)
        self.browser.setUrl(self._to_qurl(self._search_url))

    def _to_qurl(self, url):
        from PyQt5.QtCore import QUrl
        return QUrl(url)

    def _set_pending_load_callback(self, cb):
        self._pending_load_callback = cb

    def _on_load_finished(self, ok):
        cb = self._pending_load_callback
        self._pending_load_callback = None
        if cb is not None:
            # Give the page a moment to render dynamic content
            QTimer.singleShot(3000, lambda: cb(ok))

    def _after_search_load(self, ok):
        if self._stop_requested:
            self._finish("توسط کاربر متوقف شد")
            return
        if self._paused:
            QTimer.singleShot(1000, lambda: self._after_search_load(ok))
            return
        if not ok:
            self.log.emit("⚠️ بارگذاری صفحه جستجو ناموفق بود. ادامه می‌دهیم...")
        # try dismiss popups
        try:
            self.browser.page().runJavaScript(DISMISS_POPUPS_JS)
        except Exception:
            pass
        self._phase = "collecting"
        self.status.emit("در حال جمع‌آوری لینک پست‌ها...")
        self.log.emit("📥 در حال جمع‌آوری لینک پست‌ها...")
        self._collected_scrolls = 0
        QTimer.singleShot(1000, self._collect_posts)

    def _collect_posts(self):
        if self._stop_requested:
            self._finish("توسط کاربر متوقف شد")
            return
        if self._paused:
            QTimer.singleShot(1000, self._collect_posts)
            return

        def handle_result(result):
            links = []
            try:
                data = json.loads(result) if isinstance(result, str) else (result or {})
                if isinstance(data, dict) and data.get("ok"):
                    links = data.get("links", []) or []
            except Exception:
                links = []

            # merge
            for u in links:
                if u not in self._post_links:
                    self._post_links.append(u)

            self.log.emit("🔗 تعداد لینک‌های پیدا شده: {}".format(len(self._post_links)))

            target = int(self._config.get("max_comments", 20) or 20)
            need = max(target, 5)

            if len(self._post_links) < need and self._collected_scrolls < self._max_scrolls:
                self._collected_scrolls += 1
                self.log.emit("↕️ اسکرول برای بارگذاری بیشتر ({}/{})...".format(self._collected_scrolls, self._max_scrolls))
                self.browser.page().runJavaScript(SCROLL_JS, lambda _r: QTimer.singleShot(2500, self._collect_posts))
                return

            if not self._post_links:
                self.log.emit("❌ هیچ پستی پیدا نشد. ممکن است لاگین نکرده باشید، یا متن جستجو نتیجه‌ای نداشته باشد، یا ساختار صفحه تغییر کرده باشد.")
                self._finish("پستی پیدا نشد")
                return

            self.log.emit("✅ جمع‌آوری لینک‌ها تمام شد. تعداد: {}".format(len(self._post_links)))
            self._index = 0
            self._open_next_post()

        self.browser.page().runJavaScript(COLLECT_POSTS_JS, handle_result)

    def _open_next_post(self):
        if self._stop_requested:
            self._finish("توسط کاربر متوقف شد")
            return
        if self._paused:
            QTimer.singleShot(1000, self._open_next_post)
            return

        max_comments = int(self._config.get("max_comments", 20) or 20)
        if self._done_count >= max_comments:
            self._finish("به تعداد هدف رسید")
            return
        if self._index >= len(self._post_links):
            self._finish("لیست پست‌ها تمام شد")
            return

        url = self._post_links[self._index]
        self._index += 1
        self._current_post_url = url
        self._phase = "commenting"
        self.status.emit("در حال باز کردن پست ({}/{})...".format(self._done_count + 1, max_comments))
        self.log.emit("📄 باز کردن پست: {}".format(url))
        self._set_pending_load_callback(lambda ok, post_url=url: self._after_post_load(ok, post_url))
        self.browser.setUrl(self._to_qurl(url))

    def _after_post_load(self, ok, post_url):
        if self._stop_requested:
            self._finish("توسط کاربر متوقف شد")
            return
        if self._paused:
            QTimer.singleShot(1000, lambda: self._after_post_load(ok, post_url))
            return
        if not ok:
            self._record_result(post_url, "failed", "بارگذاری پست ناموفق بود")
            self._schedule_next_comment()
            return

        # dismiss popups
        try:
            self.browser.page().runJavaScript(DISMISS_POPUPS_JS)
        except Exception:
            pass

        comment_text = (self._config.get("comment_text") or "").strip()
        if not comment_text:
            self._record_result(post_url, "failed", "متن کامنت خالی است")
            self._finish("متن کامنت خالی است")
            return

        self.status.emit("در حال ارسال کامنت...")
        self.log.emit("✍️ درج متن کامنت...")

        js = make_prepare_comment_js(comment_text)

        def handle_prepare_result(result):
            ok_flag = False
            error = ""
            try:
                data = json.loads(result) if isinstance(result, str) else (result or {})
                if isinstance(data, dict):
                    ok_flag = bool(data.get("ok"))
                    error = data.get("error", "")
                else:
                    ok_flag = False
                    error = "پاسخ نامعتبر"
            except Exception as e:
                ok_flag = False
                error = "خطا در خواندن نتیجه: {}".format(e)

            if not ok_flag:
                hint = error
                if error == "COMMENT_BOX_NOT_FOUND":
                    hint = "باکس کامنت پیدا نشد (احتمالاً لاگین نیستید یا ساختار صفحه فرق کرده)"
                self._record_result(post_url, "failed", hint)
                self._schedule_next_comment()
                return

            # Wait a bit then click submit
            QTimer.singleShot(1200, lambda: self._submit_comment(post_url))

        self.browser.page().runJavaScript(js, handle_prepare_result)

    def _submit_comment(self, post_url):
        if self._stop_requested:
            self._finish("توسط کاربر متوقف شد")
            return
        if self._paused:
            QTimer.singleShot(1000, lambda: self._submit_comment(post_url))
            return

        self.log.emit("📨 کلیک روی دکمه ارسال...")

        def handle_submit_result(result):
            ok_flag = False
            error = ""
            warning = ""
            method = ""
            try:
                data = json.loads(result) if isinstance(result, str) else (result or {})
                if isinstance(data, dict):
                    ok_flag = bool(data.get("ok"))
                    error = data.get("error", "")
                    warning = data.get("warning", "")
                    method = data.get("method", "")
                else:
                    ok_flag = False
                    error = "پاسخ نامعتبر از اسکریپت"
            except Exception as e:
                ok_flag = False
                error = "خطا در خواندن نتیجه: {}".format(e)

            if ok_flag:
                msg = "کامنت ارسال شد"
                if method:
                    msg += " (روش: {})".format(method)
                if warning:
                    msg += " - {}".format(warning)
                self._record_result(post_url, "success", msg)
            else:
                hint = error
                if error == "COMMENT_BOX_NOT_FOUND":
                    hint = "باکس کامنت پیدا نشد"
                elif error == "POST_BUTTON_DISABLED":
                    hint = "دکمه ارسال غیرفعال بود (احتمالاً متن ثبت نشد یا محدودیت اینستاگرام)"
                elif error == "COMMENT_TEXT_EMPTY_AFTER_SET":
                    hint = "متن کامنت در باکس ثبت نشد (احتمالاً اینستاگرام ساختار صفحه را تغییر داده)"
                self._record_result(post_url, "failed", hint)

            self._schedule_next_comment()

        self.browser.page().runJavaScript(SUBMIT_COMMENT_JS, handle_submit_result)

    def _record_result(self, post_url, status, message):
        row = {
            "time": now_str(),
            "search_text": self._config.get("search_text", ""),
            "post_url": post_url,
            "comment": self._config.get("comment_text", ""),
            "status": status,
            "message": message,
        }
        try:
            append_report_row(row)
        except Exception as e:
            self.log.emit("⚠️ خطا در ذخیره گزارش: {}".format(e))
        self.report_row.emit(row)
        if status == "success":
            self._done_count += 1
            self.log.emit("✅ {} | {}".format(message, post_url))
        else:
            self.log.emit("❌ {} | {}".format(message, post_url))
        max_comments = int(self._config.get("max_comments", 20) or 20)
        self.progress.emit(self._done_count, max_comments)

    def _schedule_next_comment(self):
        if self._stop_requested:
            self._finish("توسط کاربر متوقف شد")
            return
        if self._paused:
            self._phase = "waiting_interval"
            self.status.emit("مکث")
            return

        max_comments = int(self._config.get("max_comments", 20) or 20)
        if self._done_count >= max_comments:
            self._finish("به تعداد هدف رسید ({})".format(self._done_count))
            return
        if self._index >= len(self._post_links):
            self._finish("لیست پست‌ها تمام شد")
            return

        interval = int(self._config.get("interval_seconds", 60) or 60)
        # add a small jitter to look more human and reduce risk
        jitter = random.randint(0, min(15, max(3, interval // 5)))
        wait_sec = max(5, interval + jitter)
        self._phase = "waiting_interval"
        self.status.emit("انتظار تا کامنت بعدی ({} ثانیه)...".format(wait_sec))
        self.log.emit("⏳ انتظار {} ثانیه تا کامنت بعدی...".format(wait_sec))
        QTimer.singleShot(wait_sec * 1000, self._open_next_post)
