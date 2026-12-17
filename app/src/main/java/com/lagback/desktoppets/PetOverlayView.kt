package com.lagback.desktoppets

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.os.Handler
import android.os.Looper
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.view.ViewConfiguration
import kotlin.random.Random

class PetOverlayView(context: Context) : View(context) {
    private val sheet: Bitmap = context.assets.open("sheet.png").use {
        BitmapFactory.decodeStream(it)
    }
    private val paint = Paint().apply { isFilterBitmap = false }
    private val handler = Handler(Looper.getMainLooper())
    private val windowManager = context.getSystemService(Context.WINDOW_SERVICE) as WindowManager
    private val densityScale = 4
    private val frameSize = 32
    private val idleFrames = intArrayOf(0, 4)
    private val walkFrames = intArrayOf(1, 2, 5, 6, 9, 10)
    private val sleepFrames = intArrayOf(12, 13, 14, 15)

    private var state = "idle"
    private var frames = idleFrames
    private var framePosition = 0
    private var direction = 1
    private var paused = false
    private var dragging = false
    private var touchOffsetX = 0f
    private var touchOffsetY = 0f
    private var downRawX = 0f
    private var downRawY = 0f
    private var lastTapAt = 0L
    private val touchSlop = ViewConfiguration.get(context).scaledTouchSlop
    private var lastFrameAt = 0L
    private var lastUpdateAt = 0L
    private var nextBehaviorAt = System.currentTimeMillis() + 2500L
    private var targetX = 0
    private var moveSpeed = 0f

    private val tick = object : Runnable {
        override fun run() {
            val now = System.currentTimeMillis()
            if (!paused && !dragging) updatePet(now)
            handler.postDelayed(this, 50L)
        }
    }

    init {
        targetX = 0
        lastFrameAt = System.currentTimeMillis()
        lastUpdateAt = lastFrameAt
        handler.post(tick)
    }

    private fun updatePet(now: Long) {
        val params = layoutParams as? WindowManager.LayoutParams ?: return
        val dt = ((now - lastUpdateAt).coerceAtMost(100L)) / 1000f
        lastUpdateAt = now

        if (state == "walk") {
            val step = (moveSpeed * dt).toInt().coerceAtLeast(1)
            params.x += direction * step
            val screenWidth = resources.displayMetrics.widthPixels
            val maxX = (screenWidth - width).coerceAtLeast(0)
            if (params.x <= 0 || params.x >= maxX || (direction > 0 && params.x >= targetX) || (direction < 0 && params.x <= targetX)) {
                params.x = params.x.coerceIn(0, maxX)
                windowManager.updateViewLayout(this, params)
                moveSpeed = 0f
                setState("idle")
                nextBehaviorAt = now + Random.nextLong(1800L, 4000L)
            } else {
                windowManager.updateViewLayout(this, params)
            }
        } else if (now >= nextBehaviorAt) {
            chooseBehavior(now)
        }

        val fps = when (state) {
            "walk" -> 8L
            "sleep" -> 2L
            else -> 2L
        }
        if (now - lastFrameAt >= 1000L / fps) {
            framePosition = (framePosition + 1) % frames.size
            lastFrameAt = now
            invalidate()
        }
    }

    private fun chooseBehavior(now: Long) {
        when (Random.nextInt(100)) {
            in 0..9 -> {
                setState("sleep")
                nextBehaviorAt = now + Random.nextLong(7000L, 14000L)
            }
            in 10..24 -> {
                setState("sit")
                nextBehaviorAt = now + Random.nextLong(3000L, 6500L)
            }
            else -> {
                val screenWidth = resources.displayMetrics.widthPixels
                val maxX = (screenWidth - width).coerceAtLeast(0)
                direction = if (maxX <= 0) 1 else if (Random.nextBoolean()) 1 else -1
                val distance = Random.nextInt(90, 220)
                targetX = (paramsX() + direction * distance).coerceIn(0, maxX)
                if (targetX == paramsX()) {
                    direction *= -1
                    targetX = (paramsX() + direction * distance).coerceIn(0, maxX)
                }
                moveSpeed = Random.nextInt(35, 56).toFloat()
                setState("walk")
                nextBehaviorAt = now + 20_000L
            }
        }
    }

    private fun paramsX(): Int = (layoutParams as? WindowManager.LayoutParams)?.x ?: 0

    private fun setState(newState: String) {
        state = newState
        frames = when (newState) {
            "walk" -> walkFrames
            "sleep" -> sleepFrames
            "sit" -> intArrayOf(11)
            "held" -> intArrayOf(6)
            else -> idleFrames
        }
        framePosition = 0
        lastFrameAt = System.currentTimeMillis()
        invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val frame = frames[framePosition % frames.size]
        val sourceX = (frame % 4) * frameSize
        val sourceY = (frame / 4) * frameSize
        val source = Rect(sourceX, sourceY, sourceX + frameSize, sourceY + frameSize)
        val destination = Rect(0, 0, width, height)

        if (direction < 0 && state == "walk") {
            canvas.save()
            canvas.scale(-1f, 1f, width / 2f, height / 2f)
            canvas.drawBitmap(sheet, source, destination, paint)
            canvas.restore()
        } else {
            canvas.drawBitmap(sheet, source, destination, paint)
        }
    }

    override fun onTouchEvent(event: MotionEvent): Boolean {
        val params = layoutParams as? WindowManager.LayoutParams ?: return false
        when (event.action) {
            MotionEvent.ACTION_DOWN -> {
                downRawX = event.rawX
                downRawY = event.rawY
                touchOffsetX = event.rawX - params.x
                touchOffsetY = event.rawY - params.y
                dragging = false
                return true
            }
            MotionEvent.ACTION_MOVE -> {
                if (!dragging) {
                    val dx = event.rawX - downRawX
                    val dy = event.rawY - downRawY
                    if (kotlin.math.hypot(dx.toDouble(), dy.toDouble()) > touchSlop) {
                        dragging = true
                        moveSpeed = 0f
                        setState("held")
                    }
                }
                if (dragging) {
                    params.x = (event.rawX - touchOffsetX).toInt()
                    params.y = (event.rawY - touchOffsetY).toInt()
                    windowManager.updateViewLayout(this, params)
                }
                return true
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                val now = System.currentTimeMillis()
                if (dragging) {
                    dragging = false
                    setState("idle")
                    nextBehaviorAt = now + 2000L
                } else if (now - lastTapAt < 350L) {
                    // A double tap toggles pause without changing the current
                    // state or animation frame.
                    paused = !paused
                    lastTapAt = 0L
                } else {
                    lastTapAt = now
                }
                lastUpdateAt = now
                return true
            }
        }
        return true
    }

    fun stopAnimating() {
        handler.removeCallbacksAndMessages(null)
    }
}
