# bruceyu.net

Bruce Yu's personal website. Hosted free on GitHub Pages from the `main` branch of this repository.
Anything pushed to `main` is live at https://bruceyu.net about a minute later.

## Edit these

| What | File |
|---|---|
| Blog posts, one file each | `_source/content/posts/` |
| Front page intro, social links, oldest year shown | `_source/content/site.json` |
| About page | `_source/content/about.html` |
| Book list | `_source/content/books.html` |
| Fonts, colors, layout | `_source/static/style.css` |
| Photos | `media/` |

Everything else in the main folder is generated. Don't edit it by hand, it gets overwritten.

## Publish a change

    pip install markdown
    python _source/build.py

Then commit and push. Don't delete `CNAME`: it connects the site to bruceyu.net.

## New post

Copy a file in `_source/content/posts/`, rename it, and change the block at the top:

    ---
    slug: my-new-post
    title: "My New Post"
    date: 2027-01-15T12:00:00Z
    cover: my-photo.jpg
    description: ""
    ---
    Write here. Photo: ![](/media/my-photo.jpg)

`cover` is optional. Posts from before 2023 are unlisted but still open by direct link.

## Design notes

Text-only timeline on the front page, no photos in the list, no tags, no projects page.
Newsreader for text, Schibsted Grotesk for small labels, blue accent. Keep post text and photos modest in size.

## Domain

Registered at Wix until April 21, 2027. DNS records are also managed there.
