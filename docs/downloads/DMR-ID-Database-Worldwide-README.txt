Worldwide DMR ID database — DM-32UV / MR513 CPS
Posted December 31, 2026.

The worldwide list checked on December 31, 2026 held 321,311 DMR IDs.
ID listings change as people register, so download a fresh copy from
RadioID when you load it - do not rely on an old saved file, and check
the posted date above before you rely on these instructions/count.

RadioID policy
RadioID does not allow mirroring, re-publishing, or redistributing its
database as a public download without written permission, so the
worldwide CSV is NOT hosted on the MR513 site. Get it directly from
the source: RadioID Database Dump Files
https://radioid.net/database/dumps
Download user.csv yourself from that page.

How to load it (Web CPS or Windows MR513 CPS, DM-32UV only)
1. READ FROM RADIO first. Backup downloads. Do not skip this.
2. Settings tab > DMR ID database.
3. Leave the format dropdown on Format C (compact).
4. Import records CSV and pick the user.csv you downloaded from RadioID.
   Status should show the record count is ready.
5. WRITE TO RADIO in the SAME session, right after importing.
   IMPORTANT: do not Save .bin, close, reopen, and then write. The CPS
   only copies the ID database to the radio when the import is pending
   in that same session. Saving/reopening first can silently leave the
   old (or no) database on the radio while the CPS still shows a count.
6. Do not unplug or turn the radio off during the write. The worldwide
   database changes many blocks, so it takes longer than a normal write.
7. After writing, READ the radio again and check Settings > DMR ID
   database shows Format C and the record count. Export records CSV
   and search a known ID to confirm it landed.

Notes
- Caller names only show for IDs in the database on the radio. A
  worldwide database names callers on TG 91 and other worldwide
  talkgroups; a Florida-only or USA-only file will not.
- The CPS import takes the RadioID user.csv shape (RADIO_ID first,
  then callsign/name/city/state/country) as well as id,text files.
- Re-download and re-import a fresh user.csv later the same way to
  update as new IDs are registered.
