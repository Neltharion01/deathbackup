Android system backup script. Runs on device, with root

Approx algorithm:
- backup all 3rd-party installed apks (/data/app)
- backup app data (/data/data)
- backup internalsd (/data/media/0)
- dump settings

Restore algorithm (NOT IMPLEMENTED):
- reinstall each app
- unpack data, fix permissions and context
- unpack media
- apply settings

RESTORE PART IS NOT WRITTEN YET. Also, android system is an insanely complex shit and it is hard to backup it properly and then restore with 1 to 1 identical state

License: MIT. Copyright 2026 Neltharion01
