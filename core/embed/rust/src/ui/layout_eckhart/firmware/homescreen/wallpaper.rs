//! Wallpapers built into the firmware (DK2 and xw1), generated from
//! dk2/wallpapers. The storage keeps only a 4-byte marker instead of the image:
//! "XWP" followed by the 1-based wallpaper number. A marker is not a valid
//! image, so a host can't set one and firmware without this list falls back to
//! the default homescreen.

use crate::io::BinaryData;

const MARKER: [u8; 3] = *b"XWP";
const MARKER_LEN: usize = MARKER.len() + 1;

macro_rules! wallpaper {
    ($file:literal) => {
        include_bytes!(concat!("../../../../../../../../dk2/wallpapers/", $file))
    };
}

static WALLPAPERS: [&[u8]; 10] = [
    wallpaper!("01.jpg"),
    wallpaper!("02.jpg"),
    wallpaper!("03.jpg"),
    wallpaper!("04.jpg"),
    wallpaper!("05.jpg"),
    wallpaper!("06.jpg"),
    wallpaper!("07.jpg"),
    wallpaper!("08.jpg"),
    wallpaper!("09.jpg"),
    wallpaper!("10.jpg"),
];

/// Replaces a wallpaper marker with the built-in image. Any other data,
/// including an unknown wallpaper number, is returned unchanged.
pub fn resolve_wallpaper(image: BinaryData<'static>) -> BinaryData<'static> {
    if image.len() != MARKER_LEN {
        return image;
    }
    let mut marker = [0u8; MARKER_LEN];
    if image.read(0, &mut marker) != MARKER_LEN || marker[..MARKER.len()] != MARKER {
        return image;
    }
    usize::from(marker[MARKER.len()])
        .checked_sub(1)
        .and_then(|index| WALLPAPERS.get(index))
        .map_or(image, |data| (*data).into())
}
