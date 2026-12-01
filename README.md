# Team expenses

A small internal tool to practise with an AI software factory in Claude Code. The team logs expenses in a web page and sees the total per category. Python standard library only: nothing to install.

## Use it in the workshop

You need Python 3.10 or later, Claude Code, and the GitHub CLI signed in (`gh auth login`).

1. Make your own copy of this repository. Private is fine. Replace `my-team-expenses` with any name:

   ```bash
   gh repo create my-team-expenses --template greggmcolab/team-expenses --private --clone
   cd my-team-expenses
   ```

   Or click **Use this template** at the top of this page, then clone your copy.

2. Add the four sample issues to your copy:

   ```bash
   bash scripts/create-sample-issues.sh
   ```

3. Follow the workshop guide from Part 2: install the factory, label an issue `factory`, run `/factory run`.

The sample issues are three small features and one oversized request, so you can see the factory build, review and merge, and see intake cut down or reject an issue.

## Run it

```bash
python3 server.py --port 8080
```

Open http://127.0.0.1:8080.

## Test it

```bash
python3 -m unittest discover -s tests -t .
```

## License

MIT. See [LICENSE](LICENSE).
