use sys::time::Duration;

use super::super::super::component::ConnectionIndicator;
use super::super::constant::SCREEN;
use super::super::theme;
use crate::trezorhal::power_manager::{self, ChargingState};
use crate::ui::component::{Component, Event, EventCtx, Never, Timer};
use crate::ui::display::Color;
use crate::ui::event::TouchEvent;
use crate::ui::geometry::{Insets, Offset, Point, Rect};
use crate::ui::shape::{self, Renderer};

/// Small battery shown over a wallpaper (DK2 and xw1) instead of the status
/// row. The charge level is green while a host is connected.
///
/// Hidden by default. Shown for a while after a touch in the upper half of the
/// screen or when a host connects or disconnects, and all the time when the
/// battery is low and not charging.
pub(super) struct WallpaperStatus {
    connection: ConnectionIndicator,
    charging: bool,
    /// State of charge (0-100) [%]
    soc: u8,
    timer: Timer,
    visible: bool,
}

impl WallpaperStatus {
    const HIDE_AFTER: Duration = Duration::from_millis(3000);
    const SOC_LOW: u8 = 20;
    const SOC_CRITICAL: u8 = 10;

    /// Battery outline without the terminal, in the top right corner
    const BODY: Rect = Rect::from_top_left_and_size(
        Point::new(SCREEN.x1 - theme::PADDING - 38, 28),
        Offset::new(35, 19),
    );
    const BORDER: i16 = 2;
    const GAP: i16 = 2;

    pub fn new() -> Self {
        let mut status = Self {
            connection: ConnectionIndicator::new_polled(),
            charging: false,
            soc: 0,
            timer: Timer::new(),
            visible: false,
        };
        status.update_power();
        status
    }

    fn update_power(&mut self) {
        self.soc = power_manager::soc();
        self.charging = matches!(power_manager::charging_state(), ChargingState::Charging);
    }

    fn is_low(&self) -> bool {
        self.soc < Self::SOC_LOW && !self.charging
    }

    fn show(&mut self, ctx: &mut EventCtx) {
        self.visible = true;
        self.timer.start(ctx, Self::HIDE_AFTER);
        ctx.request_paint();
    }

    fn level_color(&self) -> Color {
        if self.is_low() {
            if self.soc < Self::SOC_CRITICAL {
                theme::RED
            } else {
                theme::YELLOW
            }
        } else if self.connection.connected {
            theme::GREEN_BRIGHT
        } else {
            theme::WHITE
        }
    }
}

impl Component for WallpaperStatus {
    type Msg = Never;

    fn place(&mut self, bounds: Rect) -> Rect {
        bounds
    }

    fn event(&mut self, ctx: &mut EventCtx, event: Event) -> Option<Self::Msg> {
        if self.connection.event(ctx, event).is_some() {
            self.show(ctx);
        }
        match event {
            Event::Attach(_) | Event::PM(_) => {
                self.update_power();
                ctx.request_paint();
            }
            Event::Touch(TouchEvent::TouchStart(point)) if point.y <= SCREEN.height() / 2 => {
                self.show(ctx);
            }
            Event::Timer(_) if self.timer.expire(event) => {
                self.visible = false;
                ctx.request_paint();
            }
            _ => {}
        }
        None
    }

    fn render<'s>(&'s self, target: &mut impl Renderer<'s>) {
        if !self.visible && !self.is_low() {
            return;
        }

        // Soft shadow, keeps the icon readable on a light wallpaper
        for (outset, alpha) in [(8, 40), (5, 50), (2, 70)] {
            shape::Bar::new(Self::BODY.outset(Insets::uniform(outset)))
                .with_bg(theme::BLACK)
                .with_radius(5 + outset)
                .with_alpha(alpha)
                .render(target);
        }

        shape::Bar::new(Self::BODY)
            .with_fg(theme::WHITE)
            .with_bg(theme::BLACK)
            .with_thickness(Self::BORDER)
            .with_radius(5)
            .render(target);
        let terminal = Rect::from_top_left_and_size(
            Self::BODY.top_right() + Offset::new(1, 6),
            Offset::new(2, Self::BODY.height() - 12),
        );
        shape::Bar::new(terminal)
            .with_bg(theme::WHITE)
            .render(target);

        let inner = Self::BODY.shrink(Self::BORDER + Self::GAP);
        let level = (inner.width() * i16::from(self.soc.min(100)) / 100).max(2);
        shape::Bar::new(inner.with_width(level))
            .with_bg(self.level_color())
            .render(target);
    }
}
