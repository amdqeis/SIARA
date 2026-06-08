from __future__ import annotations

import smtplib
import ssl
from datetime import datetime
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile

from app.core.config import get_settings
from app.core.rbac import CurrentUser, get_current_user
from app.common.responses import SuccessResponse

router = APIRouter()

# Max image size: 5 MB
MAX_IMAGE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}


def _role_label(role: str) -> str:
    mapping = {"student": "Siswa", "teacher": "Guru", "admin": "Administrator"}
    return mapping.get(role, role.capitalize())


def _build_html_email(
    sender_name: str,
    sender_email: str,
    sender_role: str,
    category: str,
    title: str,
    description: str,
    reported_at: str,
    has_image: bool = False,
) -> str:
    role_label = _role_label(sender_role)
    description_html = description.replace("\n", "<br>")
    image_note = (
        '<tr><td style="padding:12px 18px;border-top:1px solid #e5e8ea;background:#fafbfc;">'
        '<div style="font-size:11px;color:#8fa39a;font-weight:600;margin-bottom:8px;">SCREENSHOT / LAMPIRAN</div>'
        '<img src="cid:report_image" alt="Screenshot masalah" style="max-width:100%;border-radius:8px;border:1px solid #e5e8ea;"/>'
        "</td></tr>"
    ) if has_image else ""

    return f"""
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background:#f4f5f6;font-family:'Helvetica Neue',Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f4f5f6;padding:32px 0;">
    <tr>
      <td align="center">
        <table width="600" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">

          <!-- Header -->
          <tr>
            <td style="background:#1a6b45;padding:28px 32px;">
              <table width="100%" cellpadding="0" cellspacing="0">
                <tr>
                  <td>
                    <div style="font-size:11px;color:#86efac;font-weight:600;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:6px;">Learning Arrafi</div>
                    <div style="font-size:22px;font-weight:700;color:#ffffff;">🔴 Laporan Masalah Baru</div>
                  </td>
                  <td align="right">
                    <div style="background:rgba(255,255,255,0.15);border-radius:8px;padding:8px 14px;">
                      <div style="font-size:11px;color:#d1fae5;font-weight:500;">Diterima</div>
                      <div style="font-size:12px;color:#ffffff;font-weight:600;">{reported_at}</div>
                    </div>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- Pengirim Info -->
          <tr>
            <td style="padding:24px 32px 0;">
              <div style="font-size:11px;font-weight:700;color:#8fa39a;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;">Informasi Pengirim</div>
              <table width="100%" cellpadding="0" cellspacing="0" style="background:#f4f5f6;border-radius:10px;overflow:hidden;">
                <tr><td style="padding:14px 18px;border-bottom:1px solid #e5e8ea;">
                  <span style="font-size:12px;color:#8fa39a;font-weight:500;display:inline-block;width:80px;">Nama</span>
                  <span style="font-size:13px;color:#0f1c14;font-weight:600;">{sender_name}</span>
                </td></tr>
                <tr><td style="padding:14px 18px;border-bottom:1px solid #e5e8ea;">
                  <span style="font-size:12px;color:#8fa39a;font-weight:500;display:inline-block;width:80px;">Email</span>
                  <span style="font-size:13px;color:#1a6b45;font-weight:600;">{sender_email}</span>
                </td></tr>
                <tr><td style="padding:14px 18px;">
                  <span style="font-size:12px;color:#8fa39a;font-weight:500;display:inline-block;width:80px;">Peran</span>
                  <span style="background:#e8f5ee;color:#1a6b45;font-size:11px;font-weight:700;padding:3px 10px;border-radius:999px;">{role_label}</span>
                </td></tr>
              </table>
            </td>
          </tr>

          <!-- Detail Laporan -->
          <tr>
            <td style="padding:20px 32px 0;">
              <div style="font-size:11px;font-weight:700;color:#8fa39a;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;">Detail Laporan</div>
              <table width="100%" cellpadding="0" cellspacing="0" style="border:1.5px solid #e5e8ea;border-radius:10px;overflow:hidden;">
                <tr><td style="padding:14px 18px;border-bottom:1px solid #e5e8ea;background:#fafbfc;">
                  <div style="font-size:11px;color:#8fa39a;font-weight:600;margin-bottom:4px;">KATEGORI</div>
                  <div style="font-size:13px;color:#0f1c14;font-weight:700;">{category}</div>
                </td></tr>
                <tr><td style="padding:14px 18px;border-bottom:1px solid #e5e8ea;">
                  <div style="font-size:11px;color:#8fa39a;font-weight:600;margin-bottom:4px;">JUDUL MASALAH</div>
                  <div style="font-size:14px;color:#0f1c14;font-weight:700;">{title}</div>
                </td></tr>
                <tr><td style="padding:14px 18px;{'border-bottom:1px solid #e5e8ea;' if has_image else ''}">
                  <div style="font-size:11px;color:#8fa39a;font-weight:600;margin-bottom:8px;">DESKRIPSI</div>
                  <div style="font-size:13px;color:#5a6e65;line-height:1.7;">{description_html}</div>
                </td></tr>
                {image_note}
              </table>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="padding:24px 32px 28px;">
              <div style="background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:12px 16px;">
                <div style="font-size:12px;color:#92400e;font-weight:500;">
                  💡 Balas email ini langsung ke <strong>{sender_email}</strong> untuk menghubungi pengirim.
                </div>
              </div>
              <div style="margin-top:20px;padding-top:16px;border-top:1px solid #e5e8ea;text-align:center;">
                <div style="font-size:11px;color:#8fa39a;">Email otomatis dari sistem <strong>Learning Arrafi</strong>.</div>
              </div>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""


def _send_email_task(
    sender_name: str,
    sender_email: str,
    sender_role: str,
    category: str,
    title: str,
    description: str,
    image_bytes: bytes | None,
    image_content_type: str | None,
) -> None:
    """Synchronous email sending — runs in background thread via BackgroundTasks."""
    settings = get_settings()

    if not settings.smtp_username or not settings.smtp_password or not settings.developer_email:
        print("[support] SMTP not configured — skipping email send.")
        return

    reported_at = datetime.now().strftime("%d %b %Y, %H:%M WIB")
    has_image = bool(image_bytes)

    # Use mixed for image attachments, alternative for text-only
    msg = MIMEMultipart("related") if has_image else MIMEMultipart("alternative")
    msg["Subject"] = f"[Laporan Masalah] {category} — \"{title}\""
    msg["From"] = f"{settings.smtp_from_name} <{settings.smtp_username}>"
    msg["To"] = settings.developer_email
    msg["Reply-To"] = sender_email

    html_body = _build_html_email(
        sender_name=sender_name,
        sender_email=sender_email,
        sender_role=sender_role,
        category=category,
        title=title,
        description=description,
        reported_at=reported_at,
        has_image=has_image,
    )
    plain_body = (
        f"Laporan Masalah Baru\n\n"
        f"Dari  : {sender_name} ({sender_email})\n"
        f"Peran : {_role_label(sender_role)}\n"
        f"Waktu : {reported_at}\n\n"
        f"Kategori : {category}\n"
        f"Judul    : {title}\n\n"
        f"Deskripsi:\n{description}\n"
        + ("\n[Lampiran screenshot tersedia di versi HTML email]\n" if has_image else "")
    )

    if has_image:
        # related → alternative (text) + image inline
        alt_part = MIMEMultipart("alternative")
        alt_part.attach(MIMEText(plain_body, "plain", "utf-8"))
        alt_part.attach(MIMEText(html_body, "html", "utf-8"))
        msg.attach(alt_part)

        # Determine subtype from content-type (e.g. "image/png" → "png")
        img_subtype = (image_content_type or "image/png").split("/")[-1]
        img_part = MIMEImage(image_bytes, _subtype=img_subtype)
        img_part.add_header("Content-ID", "<report_image>")
        img_part.add_header("Content-Disposition", "inline", filename=f"screenshot.{img_subtype}")
        msg.attach(img_part)
    else:
        msg.attach(MIMEText(plain_body, "plain", "utf-8"))
        msg.attach(MIMEText(html_body, "html", "utf-8"))

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.ehlo()
            server.starttls(context=context)
            server.login(settings.smtp_username, settings.smtp_password)
            server.sendmail(settings.smtp_username, settings.developer_email, msg.as_string())
        print(f"[support] Email laporan berhasil dikirim: '{title}' dari {sender_email}")
    except Exception as exc:
        print(f"[support] Gagal mengirim email: {exc}")


@router.post("/support/report", response_model=SuccessResponse, tags=["support"])
async def submit_report(
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
    category: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    screenshot: Optional[UploadFile] = File(None),
) -> SuccessResponse:
    """
    Kirim laporan masalah dari pengguna yang sudah login.
    Mendukung lampiran gambar (opsional, max 5 MB).
    Email dikirim di background — response langsung 200 OK.
    """
    # Validate fields
    if not category.strip():
        from app.core.exceptions import BadRequestError
        raise BadRequestError("Kategori wajib diisi.")
    if not title.strip() or len(title.strip()) < 3:
        from app.core.exceptions import BadRequestError
        raise BadRequestError("Judul masalah minimal 3 karakter.")
    if not description.strip() or len(description.strip()) < 10:
        from app.core.exceptions import BadRequestError
        raise BadRequestError("Deskripsi masalah minimal 10 karakter.")

    # Process optional image
    image_bytes: bytes | None = None
    image_content_type: str | None = None

    if screenshot and screenshot.filename:
        content_type = screenshot.content_type or ""
        if content_type not in ALLOWED_IMAGE_TYPES:
            from app.core.exceptions import BadRequestError
            raise BadRequestError("Format gambar tidak didukung. Gunakan JPG, PNG, GIF, atau WebP.")
        raw = await screenshot.read()
        if len(raw) > MAX_IMAGE_BYTES:
            from app.core.exceptions import BadRequestError
            raise BadRequestError("Ukuran gambar maksimal 5 MB.")
        image_bytes = raw
        image_content_type = content_type

    role_str = current_user.role.value if hasattr(current_user.role, "value") else str(current_user.role)

    background_tasks.add_task(
        _send_email_task,
        sender_name=current_user.name,
        sender_email=str(current_user.email),
        sender_role=role_str,
        category=category.strip(),
        title=title.strip(),
        description=description.strip(),
        image_bytes=image_bytes,
        image_content_type=image_content_type,
    )

    return SuccessResponse(data={"message": "Laporan berhasil dikirim. Terima kasih atas masukan Anda."})
