import { LightningElement } from 'lwc';
import predict from '@salesforce/apex/DigitClassifierService.predict';

export default class DigitPad extends LightningElement {
    message = 'Draw one digit.';
    drawing = false;
    pen;
    ticket = 0;

    renderedCallback() {
        if (!this.pen) {
            this.pen = this.refs.pad.getContext('2d');
            this.clear();
        }
    }

    clear() {
        this.ticket++;
        this.pen.fillStyle = 'black';
        this.pen.fillRect(0, 0, 280, 280);
        this.pen.lineWidth = 20;
        this.pen.lineCap = 'round';
        this.pen.lineJoin = 'round';
        this.pen.strokeStyle = 'white';
        this.message = 'Draw one digit.';
    }

    start(event) {
        this.drawing = true;
        this.refs.pad.setPointerCapture(event.pointerId);
        this.pen.beginPath();
        this.pen.moveTo(event.offsetX, event.offsetY);
        this.pen.lineTo(event.offsetX, event.offsetY);
        this.pen.stroke();
    }

    move(event) {
        if (this.drawing) {
            this.pen.lineTo(event.offsetX, event.offsetY);
            this.pen.stroke();
        }
    }

    async stop() {
        if (!this.drawing) return;
        this.drawing = false;
        const ticket = ++this.ticket;
        this.message = 'Reading...';
        try {
            const result = await predict({ image: this.refs.pad.toDataURL('image/png') });
            if (ticket !== this.ticket) return;
            this.message = result.blank
                ? 'That looks blank.'
                : `I read a ${result.digit} (${(result.confidence * 100).toFixed(1)}%)`;
        } catch (error) {
            if (ticket === this.ticket) this.message = error.body?.message || 'Something went wrong.';
        }
    }
}
