# Class 22 AI Log - Real users, real feedback

## What I built or worked on today

Prof. Neeldhara's usability points arrived as issues (#18 to #21), another group tried Sesh for the first time in the swap and test, and Advait from InsIIT came to class to go through each team's app with its captain.
- One thing a tester struggled with: Sai Krishna (CabShare team) tried Sesh on his laptop. It was a narrow phone-sized column in the middle of the window ("Why is it so narrow? Half my screen is empty."), and every sesh opened as a new page.
- What I changed because of it: my pull request [#40](https://github.com/devansh-lodha/cs437-saab-hack/pull/40) (S74), merged on 15 Nov. On screens 1024 px and wider, a picked sesh or ask opens in a pane beside the board, and Post and You open as sheets over it, while each stays a plain link to its own page. Phones look the same as before.

## Tool used

Claude Code with Claude Opus 5.5.

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

Typist. After Sai Krishna's session I asked Claude for "a beautiful desktop ui as well in addition to the current mobile ui", and it built #40 and checked it in the browser at five window sizes.

## What I wrote / figured out myself

- A desktop layout should not become a second app. Every pane and sheet stays a plain link to its own page, so phones and browsers without scripts work exactly as before.
- Live updates must wait while someone is typing or has a sheet open, or the page moves under them.

## How I verified it works

- #40 was checked in the browser at 1440x900, 1280x560, 1024x768, 768x1024 and 375x812, in Light and Dark, as two people.
- `http_flows::wide_screens_open_seshes_and_asks_in_a_pane_and_post_and_you_as_sheets` covers the markup.

## What I still don't understand

I understand the layout for now, but browsers without the `scripting` media feature (Chrome before 120, Safari before 17, Firefox before 113) keep the plain wide board, and I don't know how many people on campus that is.
