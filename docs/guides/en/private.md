[All guides](README.md) · [Deutsch](../de/private.md) · [Nederlands](../nl/private.md)

C.R.A.P. Covers 2.2.0 · Troubleshooting and details

# Report a problem privately

You can describe a failed edit without sending a song. Start with a new message to office@trappl.net for anything private.

## 1. Describe the setup

Copy the Covers version from the top bar. Note OS and release, desktop and display session, browser, package and audio format.

List the buttons You pressed, what You expected, what happened and whether the file changed.

## 2. Export only the tag structure

Click the affected filename and choose **Export tag layout** in **Artwork inspector**. Open `crap-covers-tag-layout.json` in a text editor before attaching it.

It lists tag types and sizes without song text, paths, artwork or audio. If the file cannot be inspected, quote the error instead.

[![Tide with two embedded pictures in two stores, one nearby picture and Export tag layout.](../images/11-stores.png)](../images/11-stores.png)

The test screenshot shows where **Export tag layout** appears beneath the filename. A screenshot of Your own files may reveal paths and pictures that the export omits. · [Open full-size screenshot](../images/11-stores.png)

## 3. Remove private details

Crop or redact usernames, paths, titles, album art and other tabs. Leave out launch URLs, session secrets and unrelated logs.

If a screenshot is sensitive, quote the error instead. Check the draft and recipients before sending.

## 4. Choose a channel

For public bugs or feature requests search existing GitHub issues first. Contribute a tested change from a fork via a pull request.

Use Discussions if enabled. Email also works for successes, cross-links, cooperation, sponsorship and advertising inquiries.

> If You posted a session URL accidentally, remove it and stop that Covers session safely after pending writes finish.

## Links

- [Private email](mailto:office@trappl.net)
- [Search issues](https://github.com/TehStroj/CRAPCovers/issues)
- [Open a public issue](https://github.com/TehStroj/CRAPCovers/issues/new)
- [Code and pull requests](https://github.com/TehStroj/CRAPCovers/pulls)

## Related guides

- [Report an unexpected result](report.md)
- [Share a setup that works](feedback.md)

---

← [Previous · What does “verified” mean?](verify.md)
